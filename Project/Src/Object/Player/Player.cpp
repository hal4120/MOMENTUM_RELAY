#include "Player.h"

#include "../Common/MomentumActorBase/MomentumActorBase.h"

#include "../../Utility/Utility.h"
#include "../../Manager/TimeScale/TimeScale.h"
#include <cmath>
#include <cstring>
#include <algorithm>

#include "../../Scene/SceneManager.h"
#include "../../Scene/SceneBase.h"

#include "../Common/Collider/CapsuleCollider.h"

#include "../../Manager/Camera/CurrentCamera.h"
#include "../../Manager/Camera/CameraEvent/MomentumFocusCameraEvent.h"
#include "../../Manager/Collision/CollisionManager.h"
#include "../../Manager/Input/InputManager.h"
#include "../../Scene/Common/PostEffect/TimeFreezePostEffect/TimeFreezePostEffect.h"
#include "../../Scene/Common/PostEffect/AimCrosshairPostEffect/AimCrosshairPostEffect.h"

#include "../Common/PhysicsBody/PhysicsBody.h"

#include "../Common/MotionController/GroundMotionController.h"

#include "../../Scene/Common/PostEffect/FocusLinesPostEffect/FocusLinesPostEffect.h"

#include "../../Manager/Shader/ShaderResourceManager.h"
#include "../Common/Shader/DefaultShader.h"
#include "../Common/Shader/RimLightShader.h"
#include "../Common/Shader/ModelDamageFlashShader.h"

#include "UI/MomentumIndicator.h"
#include "../../Common/WorkshopHud.h"
#include "UI/TargetMomentumArrow.h"

#include "Weapon/PlayerCollOperator.h"

#include "State/PlayerIdleState.h"
#include "State/PlayerMoveState.h"
#include "State/PlayerJumpState.h"
#include "State/PlayerAttackState.h"
#include "State/PlayerRollingState.h"


namespace {
    // 速度は１フレーム当たりの移動量。横と縦の上限を分け、上昇で水平速度を失わないようにする。
    constexpr float BoostStart = 32.0f;
    constexpr float BoostEnd = 72.0f;
    constexpr float CruiseThreshold = 16.0f;
    constexpr float MaxRelaySpeed = 48.0f;
    Vector3 CombineMomentum(Vector3 velocity, const Vector3& taken, float upwardLimit)
    {
        const Vector3 boost = taken * 2.5f;
        // 落下中でも上向きの勢いで復帰できる。逆方向の水平入力は相殺・反転に使える。
        if (boost.y > 0.0f && velocity.y < 0.0f) velocity.y = 0.0f;
        velocity += boost;
        const float speed = std::sqrt(velocity.x * velocity.x + velocity.z * velocity.z);
        if (speed > MaxRelaySpeed) {
            velocity.x *= MaxRelaySpeed / speed;
            velocity.z *= MaxRelaySpeed / speed;
        }
        if (boost.y != 0.0f) velocity.y = std::clamp(velocity.y, -48.0f, upwardLimit);
        return velocity;
    }

    class PlayerFocusShader final : public DefaultShader {
    public:
        explicit PlayerFocusShader(int model) : model(model) {}

        void Init() override {
            DefaultShader::Init();
            auto& manager = ShaderResourceManager::GetIns();
            manager.CreatePixelShader(PIXEL_SHADER_TYPE::PlayerFocus);
            pixelShaderHandle = manager.GetPixelShader(PIXEL_SHADER_TYPE::PlayerFocus);

            // MV1 materials have their own blend state. Preserve it for normal play.
            const int count = MV1GetMaterialNum(model);
            for (int i = 0; i < count; ++i)
                blendModes.push_back(MV1GetMaterialDrawBlendMode(model, i));
            MV1SetMaterialDrawBlendModeAll(model, DX_BLENDMODE_ALPHA);
        }

        void Release() override {
            for (int i = 0; i < static_cast<int>(blendModes.size()); ++i)
                MV1SetMaterialDrawBlendMode(model, i, blendModes[i]);
            DefaultShader::Release();
        }

    private:
        int model;
        std::vector<int> blendModes;
    };
}

bool Player::isFirstCameraEvent = true;

Player::Player(const Vector3& start) :
	CharacterBase(),
    spawnPosition(start),

	target(nullptr),

	stealVelocity(),
	stealSource(nullptr)
{
}

void Player::Load(void)
{
#pragma region オブジェクト設定

	// 動的オブジェクトとしての処理を有効にする
	SetColliderMobility(COLLIDER_MOBILITY::Movable);

	// 物理挙動の有効化
	EnablePhysics();

	// 重力を有効にする
	GetPhysicsBody()->SetGravityEnabled(true);

	// キャラクター用の物理挙動に設定する
	GetPhysicsBody()->SetMode(PhysicsBody::MotionMode::Character);

	// 当たり判定による押し出しを有効にする
	SetContactResponseEnabled(true);
	// 物理衝突時の重さを設定
	GetPhysicsBody()->SetMass(1.0f);
    // 着地や壁滑走で跳ね返らず、接線方向の速度を残す。
    GetPhysicsBody()->SetRestitution(0.0f);

	// 移動・ジャンプ・回避で共有するControllerを生成
	GroundMotionController* groundMotionController = new GroundMotionController();

	// アクターにMotionControllerを登録
	AddMotionController(groundMotionController);

	// モデル制御情報を設定
	groundMotionController->SetTransform(&trans);
	// 接地判定の参照先を設定
	groundMotionController->SetGroundedSource(&isGround);
	// 接地時の加速度を設定
	groundMotionController->SetGroundAcceleration(3.0f);
	// 空中時の加速度を設定
	groundMotionController->SetAirAcceleration(3.0f);
	// 慣性操作の強さを設定
	groundMotionController->SetMomentumSteering(0.065f);
    groundMotionController->SetMomentumReleaseDeceleration(0.55f);
	// 慣性操作が効く速度の閾値を設定
	groundMotionController->SetMomentumThreshold(CruiseThreshold);
	// ジャンプ力を設定
	groundMotionController->SetJumpSpeed(20.0f);

#pragma endregion

#pragma region モデル設定

	// モデルの読み込み
	trans.LoadModel("Player/PlayerR15Rig");
    r15 = trans.model >= 0;
    if (!r15) trans.LoadModel("Player/PlayerR15");
    if (r15) {
        thighs[0] = MV1SearchFrame(trans.model,"LeftUpLeg");
        thighs[1] = MV1SearchFrame(trans.model,"RightUpLeg");
        // Reserved specular powers identify materials in the custom shaders.
        for (int i=0; i<MV1GetMaterialNum(trans.model); ++i) {
            const char* name=MV1GetMaterialName(trans.model,i);
            if (!name) continue;
            if (std::strstr(name,"Amber.")) {
                MV1SetMaterialSpcPower(trans.model,i,201.f);
                MV1SetMaterialDifColor(trans.model,i,GetColorF(1,1,1,1));
                for(int j=0;j<MV1GetMeshNum(trans.model);++j)
                    if(MV1GetMeshMaterial(trans.model,j)==i) MV1SetMeshBackCulling(trans.model,j,FALSE);
            }
            else if (std::strstr(name,"Optical glass") || std::strstr(name,"Petrol mirror"))
                MV1SetMaterialSpcPower(trans.model,i,202.f);
            else if (std::strstr(name,"Energy glass"))
                MV1SetMaterialSpcPower(trans.model,i,203.f);
        }
    }
	if (trans.model < 0) trans.LoadModel("Player/Player");

	// モデルのスケール設定
	constexpr float playerHeight = 165.0f;
    trans.scale = playerHeight / 1.90f;

	// モデルの中心点のズレの補正
	trans.centerDiff = Vector3(0.0f, -0.95f, 0.0f);

	// モデルの角度のズレの補正
	trans.SetLocalRotation(Quaternion::FromRotationY(Deg2Rad(180.0f)));

#pragma endregion

#pragma region アニメーション読み込み

	// アニメーションコントローラーの生成
	CreateAnimationController();

	// アニメーションの読み込み
	for (int i = 0; i < (int)ANIME_TYPE::Max; i++) {
		AddAnimation(
			i,
			ANIME_SPEED_TABLE[i],
			ANIME_LOOP_TABLE[i],
			(ANIME_FILE_PATH + ANIME_NAME_TABLE[i] + ANIME_FILE_EXTENSION).c_str()
		);
	}

	AddAnimation(static_cast<int>(ANIME_TYPE::Max)+1,1.f,false,
        "Data/Model/Player/Animation/GrocerGreeting.mv1");
    const int swim=static_cast<int>(ANIME_TYPE::Max)+2;
    AddAnimation(swim,1.f,true,"Data/Model/Player/Animation/TreadWater.mv1");
    AddAnimation(swim+1,1.f,true,"Data/Model/Player/Animation/DogPaddle.mv1");
    AddAnimation(swim+2,1.f,true,"Data/Model/Player/Animation/FrontCrawl.mv1");
    SetPositionCorrectionFrame("Hips");
#pragma endregion

#pragma region コライダーの生成

	AddCollider(
		new CapsuleCollider(
			COLLIDER_TAG::Player,
			Vector3::Yonly(57.5f),
			Vector3::Yonly(-57.5f),
			25.0f
		)
	);

#pragma endregion

#pragma region 下位アクターの生成

	PlayerCollOperator* kickDownAttackCollOperator =
		new PlayerCollOperator(
			COLLIDER_TAG::PlayerKickDownAttack,
			10.0f,
			Vector3::Zonly(50.0f),
			trans
		);
	AddChildActor(kickDownAttackCollOperator);

	AddChildActor(new MomentumIndicator(stealVelocity, nextMarker, showNextMarker));
	AddChildActor(new TargetMomentumArrow(target));

#pragma endregion

#pragma region 状態設定

	// 待機状態
	AddState(
		STATE::Idle,
		new PlayerIdleState([&]() { PlayLocomotion(false); })
	);

	// 移動状態
	AddState(
		STATE::Move,
		new PlayerMoveState(
			10.0f, 1.5f, 300,
			*groundMotionController,
			[&]() { PlayLocomotion(false); },
			[&]() { PlayLocomotion(true); }
		)
	);

	// ジャンプ状態
	AddState(
		STATE::Jump,
		new PlayerJumpState(
			*groundMotionController,
            [&]() { AnimePlay(ANIME_TYPE::JumpStart); },
			[&]() { AnimePlay(ANIME_TYPE::JumpLoop); },
			[&]() { AnimePlay(ANIME_TYPE::JumpEnd); },
			std::bind(&Player::IsAnimeEnd, this),
			[&]() { ChangeState(STATE::Idle); }
		)
	);

	// 攻撃状態
	AddState(
		STATE::Attack,
		new PlayerAttackState(
			0.5f, 0.7f,
			*kickDownAttackCollOperator,
			[&]() { AnimePlay(ANIME_TYPE::Totta); },
			std::bind(&Player::GetAnimeRatio, this),
			[&]() { ChangeState(STATE::Idle); }
		)
	);

	// 回避状態
	AddState(
		STATE::Rolling,
		new PlayerRollingState(
			30.0f, 8.0f, // 前方速度・接地中の浮き上がり速度
			100,
			0.25f, 0.55f,
			trans.rotation,
			*groundMotionController,
			isInvincble,
			[&]() { AnimePlay(ANIME_TYPE::Rolling); },
			[&]() { return GetAnimeRatio(); },
			[&]() { ChangeState(STATE::Idle); }
		)
	);

	// 「待機状態」->「移動状態」の自動遷移登録
	RegisterStateTransition(STATE::Idle, STATE::Move);
	// 「移動状態」->「待機状態」の自動遷移登録
	RegisterStateTransition(STATE::Move, STATE::Idle);

	// 「待機状態」->「ジャンプ状態」の自動遷移登録
	RegisterStateTransition(STATE::Idle, STATE::Jump);
	// 「移動状態」->「ジャンプ状態」の自動遷移登録
	RegisterStateTransition(STATE::Move, STATE::Jump);

	// 「待機状態」->「攻撃状態」の自動遷移登録
	RegisterStateTransition(STATE::Idle, STATE::Attack);
	// 「移動状態」->「攻撃状態」の自動遷移登録
	RegisterStateTransition(STATE::Move, STATE::Attack);

	// 「待機状態」->「回避状態」の自動遷移登録
	RegisterStateTransition(STATE::Idle, STATE::Rolling);
	// 「移動状態」->「回避状態」の自動遷移登録
	RegisterStateTransition(STATE::Move, STATE::Rolling);
	// 「ジャンプ状態」->「回避状態」の自動遷移登録
	RegisterStateTransition(STATE::Jump, STATE::Rolling);


#pragma endregion

	trans.pos = spawnPosition;
}

void Player::DefaultCreateShader(void)
{
	// シェーダー登録
	CreateShader(new DefaultShader());
}

void Player::OnCollision(COLLIDER_TAG ownTag, const ColliderBase& other, const CollisionResult& result)
{
	if (other.GetTag() == COLLIDER_TAG::Goal) {
		SceneManager::GetIns().ChangeSceneFade(SCENE_ID::GameClear);
	}
}

void Player::SubOnPushed(COLLIDER_TAG ownTag, const ColliderBase& other, const Vector3& pushVec)
{
	ActorBase::SubOnPushed(ownTag, other, pushVec);
    // 接地面は除外し、横から押された壁の向きだけを次の入力補正に使う。
    const Vector3 side(pushVec.x, 0.0f, pushVec.z);
    if (side.LengthSq() > 0.000001f && pushVec.y * pushVec.y < side.LengthSq() * 0.09f) {
        static_cast<GroundMotionController*>(GetMotionController())->NoteWall(side.Normalized());
    }
    if (pushVec.y > 0 && pushVec.Abs().MaxElement().y > 0) groundActor = other.GetActor();

	if (other.GetTag() == COLLIDER_TAG::IceStage && pushVec.Abs().MaxElement().y > 0.0f) { nowIsOnIce = true; }
}

void Player::PlayLocomotion(bool dash)
{
    if (GetAnimePlayType() == static_cast<int>(ANIME_TYPE::MomentumBoost) && GetAnimeStep() < BoostEnd) return;
    const auto velocity = GetPhysicsBody()->GetVelocity();
    const float speedSq = velocity.x * velocity.x + velocity.z * velocity.z;
    if (airborneFrames >= 9.0f) {
        AnimePlay(ANIME_TYPE::JumpLoop);
    } else if (dash || speedSq > 12.0f * 12.0f) {
        AnimePlay(ANIME_TYPE::Run);
    } else {
        AnimePlay((GetState() == static_cast<int>(STATE::Move) || speedSq > 4.0f) ? ANIME_TYPE::Walk : ANIME_TYPE::Idle);
    }
}

void Player::PrepareRig(int buffer,float* params)
{
    wakeFace=buffer;
    params[4]=params[5]=params[6]=params[7]=0;
    if (!HasR15()) return;
    params[6]=1;
    for(int side=0;side<2;++side) {
        int bone=thighs[side];
        if (bone<0) continue;
        // Remove bind transform (row vectors). FBX reverses the local Z axis.
        MATRIX local=MV1GetFrameLocalMatrix(trans.model,bone);
        MATRIX rest=MV1GetFrameBaseLocalMatrix(trans.model,bone);
        MATRIX delta=MMult(local,MInverse(rest));
        float lift=atan2f(-delta.m[1][2],delta.m[2][2]);
        params[4+side]=std::clamp((lift-.24f)*1.36f,0.f,1.34f);
    }
}

void Player::Draw()
{
    // 通常のアニメ制御は維持し、描画中だけ接写用モデルに切り替える。
    const int normal = trans.model;
    trans.model = DrawModelHandle();
    if (wakeFace >= 0) SetShaderConstantBuffer(wakeFace,DX_SHADERTYPE_VERTEX,6);
    CharacterBase::Draw();
    if (wakeFace >= 0) SetShaderConstantBuffer(-1,DX_SHADERTYPE_VERTEX,6);
    trans.model = normal;
}

void Player::GreetingPose(float time)
{
    const int action=static_cast<int>(ANIME_TYPE::Max)+1;
    if (time<0) {
        AnimePlay(ANIME_TYPE::Idle);
        return;
    }
    if (GetAnimePlayType()!=action) AnimePlay(action);
    SetAnimeStep(time*60.f);
}

void Player::WakePose(float time)
{
    const int action=static_cast<int>(ANIME_TYPE::Max);
    if (time<0) {
        AnimePlay(ANIME_TYPE::Idle);
        return;
    }
    if (GetAnimePlayType()!=action) {
        AddAnimation(action,1.f,false,"Data/Model/Player/Animation/KomaWake.mv1");
        AnimePlay(action);
    }
    SetAnimeStep(time*60.f);
}

bool Player::UpdateSwimming()
{
    waterLaunch=false;
    entrySpeed=0;
    auto* body=GetPhysicsBody();
    auto v=body->GetVelocity();
    const float above=trans.pos.y-riverY;
    if (!overRiver || isFirstCameraEvent || (isGround && above>0.f) || above>62.f) {
        if (swimming) AnimePlay(ANIME_TYPE::Idle);
        swimming=false;
        return false;
    }
    if (!swimming) {
        if (above>18.f || v.y>0.f) return false;
        if (adjusting) stealVelocity=originalMomentum;
        EndBend();
        EndMomentumAim();
        SetMomentumTarget(nullptr);
        momentumPressPending=showNextMarker=false;
        ChangeState(STATE::Idle);
        swimming=true;
        airborneFrames=swimTime=0;
        // 着水時だけ落下速度を減衰させ、少し沈んでから浮き上がる。
        entrySpeed=std::abs(v.y);
        v.y=std::clamp(v.y*.36f,-13.f,0.f);
        v.x*=.55f;
        v.z*=.55f;
    }
    const float dt=TimeScale::Get();
    swimTime+=dt/60.f;
    auto dir=PlayerMoveState::InputVec();
    const bool moving=dir.LengthSq()>.0025f;
    const bool crawl=moving && Input::GetIns().GetInfo(KEY_TYPE::PlayerDash).now;
    if (moving) {
        dir.TransMatOwn(MGetRotY(CurrentCamera::Get().GetRotation().GetYaw()));
        trans.SetRotation(Quaternion::Slerp(trans.rotation,Quaternion::FromRotationY(atan2f(dir.x,dir.z)),
            1.f-expf(-.20f*dt)));
    }
    const float speed=crawl ? 8.5f : moving ? 4.2f : 0.f;
    const float response=1.f-expf(-(moving ? .12f : .17f)*dt);
    v.x+=(dir.x*speed-v.x)*response;
    v.z+=(dir.z*speed-v.z)*response;
    if (Input::GetIns().GetInfo(KEY_TYPE::PlayerJump).down && above>=-50.f && dt>0) {
        // 岸の天端まで体を持ち上げる。陸のジャンプ開始処理との二重適用を防ぐ。
        swimming=false;
        waterLaunch=true;
        v.y=27.f;
        body->SetVelocity(v);
        AnimePlay(ANIME_TYPE::JumpLoop);
        return true;
    }
    AnimePlay(static_cast<int>(ANIME_TYPE::Max)+2+(crawl ? 2 : moving ? 1 : 0));
    // 胸の高さとクロール時の肩の高さを基準に浮力と水の抵抗を加える。
    const float target=(crawl ? -4.f : -29.f)+2.2f*sinf(swimTime*3.1f);
    v.y+=(target-above)*.045f*dt;
    v.y*=expf(-.31f*dt);
    v.y-=body->GetGravityPerFrame()*dt;
    body->SetVelocity(v);
    return true;
}

void Player::SubUpdate(void)
{
    groundActor = nullptr;
	prevIsOnIce = nowIsOnIce;
	nowIsOnIce = false;

	if (isFirstCameraEvent) {
		if (!CurrentCamera::Get().IsEvent()) { isFirstCameraEvent = false; }
	}

	if (UpdateSwimming()) return;
    if (!isFirstCameraEvent && !recordingLesson) { UpdateMomentumInput(); }
    // Ignore short gaps on uneven ground. Stay airborne through the apex.
    airborneFrames = isGround ? 0.0f : airborneFrames + TimeScale::Get();
    if (GetState() == static_cast<int>(STATE::Jump) &&
        GetAnimePlayType() == static_cast<int>(ANIME_TYPE::MomentumBoost) && GetAnimeStep() >= BoostEnd) {
        AnimePlay(ANIME_TYPE::JumpLoop);
    }
    if (!isFirstCameraEvent && GetState() == static_cast<int>(STATE::Idle)) PlayLocomotion(false);
    // 高速着地時の摩擦による急減速を避け、通常走行に戻ったら標準の摩擦に戻す。
    const bool fast = static_cast<GroundMotionController*>(GetMotionController())->HasMomentum();
    GetPhysicsBody()->SetDynamicFriction(fast ? 0.0f : 0.5f);
    GetPhysicsBody()->SetStaticFriction(fast ? 0.0f : 0.65f);
	if (momentumAiming) { SetDrawType(ACTOR_DRAW_TYPE::Alpha); }
}

void Player::SubRelease(void)
{
	// SceneBase releases this scene's camera, effects and actors.
	if (momentumAiming || adjusting) { TimeScale::GetIns().ChangeDefaultTimeScale(); }
}

bool Player::CanTargetMomentum(const MomentumActorBase* actor) const
{
	if (!actor) { return false; }

	const PhysicsBody* body = actor->GetPhysicsBody();
	return body && (IsSteal() ? actor->CanReceiveMomentum() : (!body->IsFrozen() && body->GetVelocity() != 0.0f && actor->CanTakeMomentum()));
}

MomentumActorBase* Player::FindQuickMomentumTarget(unsigned long long now)
{
    const auto& camera = CurrentCamera::Get();
    const auto* scene = SceneManager::GetIns().GetScene();
    const Vector3 eye = camera.GetPos();
    const Vector3 forward = camera.GetRotation().Rotate(Vector3::Zonly(1.0f));
    const Vector3 velocity = GetPhysicsBody()->GetVelocity();
    const float speed = velocity.Length();
    const Vector3 travel = speed > 0.01f ? velocity / speed : forward;
    const float fast = std::clamp((speed - 10.0f) / (MaxRelaySpeed - 10.0f), 0.0f, 1.0f);
    const float range = 1000.0f + 1400.0f * fast;
    const float previewRange = range + 750.0f;

    struct Candidate {
        MomentumActorBase* actor;
        Vector3 center;
        float score;
        bool inRange;
    };
    std::vector<Candidate> choices;
    for (auto* actor : scene->GetActors()) {
        auto* candidate = dynamic_cast<MomentumActorBase*>(actor);
        if (!CanTargetMomentum(candidate)) continue;
        // 石台の奥にある回転軸を点検足場から操作できるようにする。
        if ((!IsSteal() || candidate == stealSource) && candidate->InspectionTarget(trans.pos)) return candidate;
        for (const auto* collider : actor->GetColliders()) {
            if (!collider->GetJudgeFlg()) continue;
            const Vector3 center = collider->GetPos();
            const Vector3 delta = center - trans.pos;
            const float distance = delta.Length();
            if (distance > previewRange) continue;
            const Vector3 sight = center - eye;
            if (sight.LengthSq() < 0.001f) continue;
            const float alignment = forward.Dot(sight.Normalized());
            if (alignment < 0.90f - 0.20f * fast) continue;
            const float ahead = distance > 0.01f ? travel.Dot(delta / distance) : 0.0f;
            // 視線と進路を優先。僅差で選択対象が毎フレーム入れ替わるのを防ぐ。
            const float score = alignment + fast * ahead * 0.32f - distance / range * 0.10f
                + (candidate == target ? 0.035f : 0.0f);
            choices.push_back({candidate, center, score, distance <= range});
        }
    }
    std::sort(choices.begin(), choices.end(), [](const Candidate& a, const Candidate& b) {
        return a.score > b.score;
    });

    // 優先度順に遮蔽を確認し、現在の対象と次の候補が揃ったら打ち切る。
    auto visible = [&](const Vector3& origin, const Vector3& center, const MomentumActorBase* actor) {
        const Vector3 ray = center - origin;
        const auto hit = scene->GetCollisionManager()->Raycast(origin, ray, ray.Length());
        return hit.IsHit() && hit.collider->GetActor() == actor;
    };
    MomentumActorBase* best = nullptr;
    MomentumActorBase* preview = nullptr;
    for (const auto& c : choices) {
        if (c.actor == best || c.actor == preview) continue;
        const bool selectable = c.inRange && !best;
        if (!selectable && (preview || IsSteal())) continue;
        if (!visible(eye, c.center, c.actor)) continue;
        if (selectable) {
            best = c.actor;
            quickVisibleAt = now;
        } else {
            preview = c.actor;
            nextMarker = c.center;
        }
        if (best && (preview || IsSteal())) break;
    }

    // 取り逃し救済は奪取だけ。通過後も壁越しや無効な対象からは奪えない。
    if (!best && !IsSteal() && now - quickVisibleAt <= 200 && CanTargetMomentum(target)) {
        for (const auto* collider : target->GetColliders()) {
            if (!collider->GetJudgeFlg()) continue;
            const Vector3 center = collider->GetPos();
            if ((center - trans.pos).LengthSq() <= 3000.0f * 3000.0f && visible(trans.pos, center, target)) {
                best = target;
                break;
            }
        }
    }
    showNextMarker = preview && preview != best;
    return best;
}

void Player::SetMomentumTarget(MomentumActorBase* actor)
{
	if (actor == target) { return; }
	if (target) { target->OnUntargeted(); }
	target = actor;
	if (target) { target->OnTargeted(); }
}

// 移動中も吸収先は胸元に追従。発生地点は値で保存し、対象の寿命に依存しない。
void Player::DrawMomentumEffects() const
{
    const auto now = GetTickCount64();
    auto age = [now](const MomentumPulse& pulse, float ms) {
        return pulse.start ? float(now - pulse.start) / ms : 1.0f;
    };
    const float take = age(intake, 235), give = age(discharge, 260), boost = age(thrust, 330);
    if (take >= 1 && give >= 1 && boost >= 1 && !IsSteal()) return;

    const Vector3 center = trans.pos + Vector3(0, 48, 0);
    const Vector3 eye(GetCameraPosition()), right(GetCameraRightVector()), up(GetCameraUpVector());
    constexpr float tau = 2.0f * DX_PI_F;
    int mode, value;
    GetDrawBlendMode(&mode,&value);
    const int cull = GetUseBackCulling();
    SetUseBackCulling(DX_CULLING_NONE);
    SetUseLighting(FALSE);
    SetUseZBuffer3D(TRUE);
    SetWriteZBuffer3D(FALSE);
    auto stroke = [&](Vector3 a, Vector3 b, float width, float opacity, bool gold) {
        Vector3 side = (b - a).Cross(eye - a);
        if (side.LengthSq() < 0.001f || opacity <= 0) return;
        side = side.Normalized() * width;
        auto band = [&](Vector3 s, COLOR_U8 color) {
            if (!color.a) return;
            const auto rgb = GetColor(color.r,color.g,color.b);
            SetDrawBlendMode(DX_BLENDMODE_ALPHA,color.a);
            const VECTOR p = (a-s).ToVECTOR(), q = (a+s).ToVECTOR();
            const VECTOR r = (b+s).ToVECTOR(), end = (b-s).ToVECTOR();
            DrawTriangle3D(p,q,r,rgb,TRUE);
            DrawTriangle3D(p,r,end,rgb,TRUE);
        };
        const int alpha = int(255 * std::clamp(opacity, 0.0f, 1.0f));
        band(side * 2.6f, gold ? GetColorU8(255,114,12,alpha/3) : GetColorU8(0,128,255,alpha/3));
        band(side, gold ? GetColorU8(255,194,45,alpha) : GetColorU8(12,235,255,alpha));
        band(side * .34f, GetColorU8(255,255,242,alpha));
    };
    auto radial = [&](float a) { return right * std::cos(a) + up * std::sin(a); };
    auto burst = [&](Vector3 point, float t, bool gold) {
        if (t < 0 || t >= 1) return;
        const float r = 32 + 107 * t * (2-t);
        for (int i=0; i<36; ++i) {
            if (i%9 < 2) continue;
            const float a = tau*i/36 + t;
            stroke(point+radial(a)*r, point+radial(a+.18f)*r, 3.4f-2*t, 1-t, gold);
        }
        for (int i=0; i<13; ++i) {
            const Vector3 dir = radial(i*2.4f);
            const float length = r * (.65f + .22f*(i%5));
            stroke(point+dir*length, point+dir*(length+36*(1-t)), 2, 1-t, gold);
        }
    };
    auto stream = [&](Vector3 from, Vector3 to, float t, bool gold) {
        if (t >= 1) return;
        for (int strand=0; strand<3; ++strand) {
            auto path = [&](float u) {
                u = std::clamp(u,0.0f,1.0f);
                const float arc = std::sin(u*DX_PI_F);
                return from+(to-from)*u + (up*64 + radial(strand*tau/3 + u*5)*44)*arc;
            };
            const float head = 1.55f*t + .05f - strand*.04f;
            for (int j=0; j<16; ++j) {
                const float u = head - j*.026f;
                const float k = 1-j/16.0f;
                stroke(path(u),path(u-.026f), (strand ? 4.f : 7.f)*k,k,gold);
            }
        }
    };
    stream(intake.point,center,take,false);
    burst(intake.point,take,false);
    stream(center,discharge.point,give,true);
    burst(discharge.point,(give-.57f)*2.32f,true);
    if (IsSteal()) {
        const float spin = tau * float(now%1250)/1250;
        auto orbit = [&](float a) { return center+Vector3(49*std::cos(a),17*std::sin(a*2),49*std::sin(a)); };
        for (int i=0; i<3; ++i) for (int j=0; j<9; ++j) {
            float a = spin+i*tau/3-j*.09f;
            stroke(orbit(a),orbit(a-.09f),2.6f, .85f-j*.09f,false);
        }
    }
    if (boost < 1) {
        burst(center,boost,true);
        const Vector3 axis = thrust.point;
        const Vector3 x = axis.Cross(std::abs(axis.y) < .95f ? Vector3(0,1,0) : Vector3(1,0,0)).Normalized();
        const Vector3 y = axis.Cross(x);
        for (int i=0; i<11; ++i) {
            const float a = tau*i/11;
            const Vector3 offset = (x*std::cos(a)+y*std::sin(a))*(37+boost*38);
            const Vector3 start = center + offset - axis*(boost*115 + (i%3)*18);
            stroke(start,start-axis*((175+32*(i%4))*(1-boost)),3.5f,1-boost,true);
        }
    }
    if (adjusting) {
        // 白い点線は元の方向、金色の矢印は離した時に加える勢い。
        SetUseZBuffer3D(FALSE);
        const Vector3 base = center - up*34;
        const Vector3 old = originalMomentum.Normalized();
        const Vector3 dir = stealVelocity.Normalized();
        const float length = (std::min)(240.f, (eye-base).Length()*.55f);
        for (int j=0; j<10; ++j) {
            const Vector3 p = base + old*(j*length*.1f);
            SetDrawBlendMode(DX_BLENDMODE_ALPHA,200);
            DrawLine3D(p.ToVECTOR(),(p+old*(length*.055f)).ToVECTOR(),GetColor(255,255,255));
        }
        const Vector3 tip = base+dir*length;
        stroke(base,tip,4,.95f,true);
        Vector3 wing = dir.Cross(eye-tip).Normalized()*(length*.08f);
        stroke(tip,tip-dir*(length*.16f)+wing,5,1,true);
        stroke(tip,tip-dir*(length*.16f)-wing,5,1,true);
        SetUseZBuffer3D(TRUE);
    }
    SetDrawBlendMode(mode,value);
    SetWriteZBuffer3D(TRUE);
    SetUseLighting(TRUE);
    SetUseBackCulling(cull);
}

bool Player::TransferMomentum(bool toSelf)
{
	if ((!toSelf || !IsSteal()) && !CanTargetMomentum(target)) { return false; }

	if (!IsSteal()) {
		stealVelocity = target->VelSteal();
        ++workLog.taken;
        intake = { GetTickCount64(), target->GetTrans().pos };
		stealSource = target;
		if (!toSelf) { return true; }
	}

	// 奪取元以外へ渡す場合は、奪取元の物理更新を速度ゼロで再開する。
	if (toSelf || stealSource != target) { stealSource->VelGive(Vector3(0.0f)); }
	// 自分に使う場合は、プレイヤーの物理ボディへ直接速度を渡す。
	if (toSelf) {
		auto* body = GetPhysicsBody();
		++relayUses;
        ++workLog.boosted;
        stealSource->OnSelfBoost();
        if (GetState() == static_cast<int>(STATE::Idle) || GetState() == static_cast<int>(STATE::Move) ||
            GetAnimePlayType() == static_cast<int>(ANIME_TYPE::JumpLoop) ||
            GetAnimePlayType() == static_cast<int>(ANIME_TYPE::MomentumBoost)) {
            // Skip the long lead-in and hold in the source clip.
            AnimePlay(ANIME_TYPE::MomentumBoost);
            SetAnimeStep(BoostStart);
        }
		const Vector3 velocity = CombineMomentum(body->GetVelocity(), stealVelocity, stealSource->UpwardBoostLimit());
        body->GiveVelocity(velocity);
        if (velocity.LengthSq() > .001f) thrust = { GetTickCount64(), velocity.Normalized() };
	}
	else {
        discharge = { GetTickCount64(), target->GetTrans().pos };
        target->VelGive(stealVelocity);
        ++workLog.given;
    }
	stealVelocity = Vector3(0.0f);
	stealSource = nullptr;
	return true;
}

void Player::StartMomentumAim()
{
	auto* camera = dynamic_cast<FollowRemoteCamera*>(&CurrentCamera::Get());
	if (!camera || camera->IsEvent()) { return; }

	camera->StartEvent(new MomentumFocusCameraEvent(*camera));
	momentumAiming = true;
	CreateShader(new PlayerFocusShader(trans.model));
	TimeScale::GetIns().ChangeTimeScale(0.01f);

	auto* scene = SceneManager::GetIns().GetScene();
	scene->AddPostEffect(new TimeFreezePostEffect());
	scene->AddPostEffect(new AimCrosshairPostEffect());
}

void Player::EndMomentumAim()
{
	if (!momentumAiming) { return; }
	momentumAiming = false;
	DefaultCreateShader();
	TimeScale::GetIns().ChangeDefaultTimeScale();

	auto* scene = SceneManager::GetIns().GetScene();
	scene->RemovePostEffect<AimCrosshairPostEffect>();
	scene->RemovePostEffect<TimeFreezePostEffect>();
	CurrentCamera::Get().EndEvent();
}

// 方向調整中のマウス入力は矢印だけに渡す。
namespace {
    class BendCameraLock final : public CameraEventBase {
        void Update(CameraBase&) override {}
        bool IsEnd() const override { return false; }
    };
}

void Player::UpdateBend()
{
    if (!adjusting) {
        adjusting = true;
        originalMomentum = stealVelocity;
        bendX = bendY = 0;
        // 視線を勢いの軸へ最短回転し、画面の右と上を同じ回転で移す。
        // 真横付近では奥行き操作がわずかな視点差で反転しないようにする。
        const auto rotation = CurrentCamera::Get().GetRotation();
        bendForward = rotation.Rotate(Vector3(0,0,1));
        Vector3 normal = originalMomentum.Normalized();
        if (normal.Dot(bendForward) < -.18f) normal = -normal;
        const auto align = [&](const Vector3& axis) {
            return axis - (bendForward + normal) *
                (axis.Dot(normal) / (1.0f + bendForward.Dot(normal)));
        };
        bendRight = align(rotation.Rotate(Vector3(1,0,0)));
        bendUp = align(rotation.Rotate(Vector3(0,1,0)));
        CurrentCamera::Get().StartEvent(new BendCameraLock());
        TimeScale::GetIns().ChangeTimeScale(.001f);
        SceneManager::GetIns().GetScene()->AddPostEffect(new TimeFreezePostEffect());
    }
    const auto mouse = Input::GetIns().GetMouseMoveVec();
    const auto stick = Input::GetIns().GetRightStickVec(false);
    bendX = std::clamp(bendX + mouse.x*.12f + stick.x*.55f, -15.f, 15.f);
    bendY = std::clamp(bendY - mouse.y*.12f - stick.y*.55f, -8.f, 8.f);

    // 毎回元の勢いから計算し、振り戻しによる速度の増減を防ぐ。
    const Vector3 dir = originalMomentum.Normalized();
    const float x = bendX * DX_PI_F / 180, y = bendY * DX_PI_F / 180;
    stealVelocity = ((dir*std::cos(x) + bendRight*std::sin(x))*std::cos(y)
        + bendUp*std::sin(y)) * originalMomentum.Length();
}

void Player::DrawBendGuide(int screenWidth, int screenHeight) const
{
    if (!adjusting) return;
    // 3Dの矢印が視線と重なっても、同じ縮尺で補正量を読めるようにする。
    const int cx = screenWidth/2, cy = screenHeight-162;
    const int x = cx + int(std::round(bendX*6)), y = cy - int(std::round(bendY*6));
    const auto gold = GetColor(255,205,66), white = GetColor(238,249,255);
    const auto dark = GetColor(10,30,46), grid = GetColor(126,164,182);
    int mode, value;
    GetDrawBlendMode(&mode,&value);
    WorkshopHud::face(cx-106,cy-65,212,130);
    DrawBox(cx-90,cy-48,cx+91,cy+49,grid,FALSE);
    DrawLine(cx-90,cy,cx+90,cy,grid);
    DrawLine(cx,cy-48,cx,cy+48,grid);
    for (int i=-75; i<=75; i+=15) DrawLine(cx+i,cy-3,cx+i,cy+3,grid);
    DrawLine(cx,cy,x,y,gold,2);
    DrawCircle(cx,cy,4,white,FALSE);
    DrawCircle(x,y,7,dark,TRUE);
    DrawCircle(x,y,5,gold,TRUE);
    const float depth = (stealVelocity.Normalized()-originalMomentum.Normalized()).Dot(bendForward);
    if (std::abs(depth) > .025f)
        WorkshopHud::center(cx,cy+36,depth>0 ? "奥へ" : "手前へ",white,FontKinds::HudSmall);

    SetDrawBlendMode(mode,value);
}

void Player::EndBend()
{
    usePending = false;
    if (!adjusting) return;
    adjusting = false;
    TimeScale::GetIns().ChangeDefaultTimeScale();
    SceneManager::GetIns().GetScene()->RemovePostEffect<TimeFreezePostEffect>();
    CurrentCamera::Get().EndEvent();
}

void Player::UpdateFocusTarget()
{
	quickVisibleAt = 0;
	const auto& camera = CurrentCamera::Get();
	const auto* scene = SceneManager::GetIns().GetScene();
	constexpr float focusRange = 3000.0f;
	const RaycastHit hit = scene->GetCollisionManager()->Raycast(
		camera.GetPos(), camera.GetRotation().Rotate(Vector3::Zonly(1.0f)), focusRange);
	// 照準に最初に当たったアクターが勢い操作に対応しているかを確認する。
	auto* aimed = hit.IsHit() ? dynamic_cast<MomentumActorBase*>(hit.collider->GetActor()) : nullptr;

	SetMomentumTarget(CanTargetMomentum(aimed) ? aimed : nullptr);
}

void Player::UpdateMomentumInput()
{
	const auto interact = Input::GetIns().GetInfo(KEY_TYPE::PlayerMomentumSteal);
	const auto use = Input::GetIns().GetInfo(KEY_TYPE::PlayerMomentumUse);
	const auto now = GetTickCount64();
    showNextMarker = false;
    if (usePending) {
        if (!use.now) {
            EndBend();
            TransferMomentum(true);
        }
        else if (now - usePressedAt >= 150) UpdateBend();
        return;
    }

    if (!momentumAiming) {
		SetMomentumTarget(FindQuickMomentumTarget(now));
	}
	else {
		UpdateFocusTarget();
	}

	if (interact.down && !CurrentCamera::Get().IsEvent()) {
		momentumPressPending = true;
		momentumPressTime = now;
	}

	if (use.down && (IsSteal() || TransferMomentum(false))) {
        usePending = true;
        usePressedAt = now;
		momentumPressPending = false;
		EndMomentumAim();
		SetMomentumTarget(nullptr);
		return;
	}

	if (!momentumPressPending) { return; }

	if (interact.up) {
		TransferMomentum(false);
		momentumPressPending = false;
		EndMomentumAim();
		SetMomentumTarget(nullptr);
	}
	else if (interact.now && !momentumAiming && now - momentumPressTime >= 250) {
		StartMomentumAim();
	}
}

void Player::ResetRelay(const Vector3& start, float yaw, bool resetUses)
{
    if (adjusting) stealVelocity = originalMomentum;
    EndBend();
    EndMomentumAim();
    SetMomentumTarget(nullptr);
    if (IsSteal()) stealSource->VelGive(stealVelocity);
    stealSource = nullptr;
    stealVelocity = Vector3(0.0f);
    airborneFrames = 0.0f;
    intake = discharge = thrust = MomentumPulse{};
    momentumPressPending = showNextMarker = false;
    groundActor = nullptr;
    swimming=waterLaunch=false;
    if (resetUses) relayUses = 0;
    GetPhysicsBody()->GiveVelocity(Vector3(0.0f));
    AnimePlay(ANIME_TYPE::Idle);
    ChangeState(STATE::Idle);
    trans.SetRotation(Quaternion::FromRotationY(yaw));
    trans.pos = start;
    trans.prevPos = start;
}
