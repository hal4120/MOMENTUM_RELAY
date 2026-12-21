#include "Player.h"

#include "../Common/MomentumActorBase/MomentumActorBase.h"

#include "../../Utility/Utility.h"
#include "../../Manager/TimeScale/TimeScale.h"
#include <cmath>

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
#include "../Common/Shader/WaterShader.h"
#include "../Common/Shader/ModelDamageFlashShader.h"

#include "UI/MomentumIndicator.h"
#include "UI/TargetMomentumArrow.h"

#include "Weapon/PlayerCollOperator.h"

#include "State/PlayerIdleState.h"
#include "State/PlayerMoveState.h"
#include "State/PlayerJumpState.h"
#include "State/PlayerAttackState.h"
#include "State/PlayerRollingState.h"


namespace {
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
	groundMotionController->SetMomentumSteering(0.2f);
	// 慣性操作が効く速度の閾値を設定
	groundMotionController->SetMomentumThreshold(40.0f);
	// ジャンプ力を設定
	groundMotionController->SetJumpSpeed(20.0f);

#pragma endregion

#pragma region モデル設定

	// モデルの読み込み
	trans.LoadModel("Player/Player");

	// モデルのスケール設定
	trans.scale = 1;

	// モデルの中心点のズレの補正
	trans.centerDiff = Vector3(0.0f, -82.5f, 0.0f);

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

	SetPositionCorrectionFrame("mixamorig:Hips");
#pragma endregion

#pragma region コライダーの生成

	AddCollider(
		new CapsuleCollider(
			COLLIDER_TAG::Player,
			Vector3::Yonly(57.5f) * trans.scale,
			Vector3::Yonly(-57.5f) * trans.scale,
			25.0f * trans.scale.MaxElementF()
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

	AddChildActor(new MomentumIndicator(stealVelocity));
	AddChildActor(new TargetMomentumArrow(target));

#pragma endregion

#pragma region 状態設定

	// 待機状態
	AddState(
		STATE::Idle,
		new PlayerIdleState([&]() { AnimePlay(ANIME_TYPE::Idle); })
	);

	// 移動状態
	AddState(
		STATE::Move,
		new PlayerMoveState(
			10.0f, 1.5f, 300,
			*groundMotionController,
			[&]() { AnimePlay(ANIME_TYPE::Walk); },
			[&]() { AnimePlay(ANIME_TYPE::Run); }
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
    if (pushVec.y > 0 && pushVec.Abs().MaxElement().y > 0) groundActor = other.GetActor();

	if (other.GetTag() == COLLIDER_TAG::IceStage && pushVec.Abs().MaxElement().y > 0.0f) { nowIsOnIce = true; }
}

void Player::SubUpdate(void)
{
    groundActor = nullptr;
	prevIsOnIce = nowIsOnIce;
	nowIsOnIce = false;

	if (isFirstCameraEvent) {
		if (!CurrentCamera::Get().IsEvent()) { isFirstCameraEvent = false; }
	}

	if (!isFirstCameraEvent) { UpdateMomentumInput(); }
	if (momentumAiming) { SetDrawType(ACTOR_DRAW_TYPE::Alpha); }
}

void Player::SubRelease(void)
{
	// SceneBase releases this scene's camera, effects and actors.
	if (momentumAiming) { TimeScale::GetIns().ChangeDefaultTimeScale(); }
}

bool Player::CanTargetMomentum(const MomentumActorBase* actor) const
{
	if (!actor) { return false; }

	const PhysicsBody* body = actor->GetPhysicsBody();
	return body && (IsSteal() || (!body->IsFrozen() && body->GetVelocity() != 0.0f));
}

MomentumActorBase* Player::FindQuickMomentumTarget() const
{
	const auto& camera = CurrentCamera::Get();
	const Vector3 origin = camera.GetPos();
	const Vector3 forward = camera.GetRotation().Rotate(Vector3::Zonly(1.0f));
	const auto* scene = SceneManager::GetIns().GetScene();

	constexpr float range = 1000.0f;
	constexpr float centerConeCos = 0.94f;
	float bestAlignment = centerConeCos;
	MomentumActorBase* best = nullptr;

	for (ActorBase* actor : scene->GetActors()) {
		// 勢い操作に対応するアクターだけを簡易選択の候補にする。
		auto* candidate = dynamic_cast<MomentumActorBase*>(actor);
		if (!CanTargetMomentum(candidate)) { continue; }

		for (const ColliderBase* collider : actor->GetColliders()) {
			if (!collider->GetJudgeFlg()) { continue; }

			const Vector3 center = collider->GetPos();
			if ((center - trans.pos).LengthSq() > range * range) { continue; }

			const Vector3 offset = center - origin;
			const float distance = offset.Length();
			if (distance <= 0.0f) { continue; }

			const Vector3 direction = offset / distance;
			const float alignment = forward.Dot(direction);
			if (alignment <= bestAlignment) { continue; }

			const RaycastHit hit = scene->GetCollisionManager()->Raycast(origin, direction, distance);
			if (hit.IsHit() && hit.collider->GetActor() == actor) {
				best = candidate;
				bestAlignment = alignment;
			}
		}
	}

	return best;
}

void Player::SetMomentumTarget(MomentumActorBase* actor)
{
	if (actor == target) { return; }
	if (target) { target->OnUntargeted(); }
	target = actor;
	if (target) { target->OnTargeted(); }
}

bool Player::TransferMomentum(bool toSelf)
{
	if ((!toSelf || !IsSteal()) && !CanTargetMomentum(target)) { return false; }

	if (!IsSteal()) {
		stealVelocity = target->VelSteal();
		stealSource = target;
		if (!toSelf) { return true; }
	}

	// 奪取元以外へ渡す場合は、奪取元の物理更新を速度ゼロで再開する。
	if (toSelf || stealSource != target) { stealSource->VelGive(Vector3(0.0f)); }
	// 自分に使う場合は、プレイヤーの物理ボディへ直接速度を渡す。
	if (toSelf) {
		constexpr float selfMomentumMultiplier = 2.5f;
		GetPhysicsBody()->GiveVelocity(stealVelocity * selfMomentumMultiplier);
	}
	else { target->VelGive(stealVelocity); }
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

void Player::UpdateMomentumInput()
{
	const auto interact = Input::GetIns().GetInfo(KEY_TYPE::PlayerMomentumSteal);
	const auto use = Input::GetIns().GetInfo(KEY_TYPE::PlayerMomentumUse);
	const auto now = GetTickCount64();

	if (!momentumAiming) {
		SetMomentumTarget(FindQuickMomentumTarget());
	}
	else {
		const auto& camera = CurrentCamera::Get();
		const auto* scene = SceneManager::GetIns().GetScene();
		constexpr float focusRange = 3000.0f;
		const RaycastHit hit = scene->GetCollisionManager()->Raycast(
			camera.GetPos(), camera.GetRotation().Rotate(Vector3::Zonly(1.0f)), focusRange);
		// 照準に最初に当たったアクターが勢い操作に対応しているかを確認する。
		auto* aimed = hit.IsHit() ? dynamic_cast<MomentumActorBase*>(hit.collider->GetActor()) : nullptr;

		SetMomentumTarget(CanTargetMomentum(aimed) ? aimed : nullptr);
	}

	if (interact.down && !CurrentCamera::Get().IsEvent()) {
		momentumPressPending = true;
		momentumPressTime = now;
	}

	if (use.down && TransferMomentum(true)) {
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
