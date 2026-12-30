#include "GameScene.h"
#include "CommuteLessonScene.h"
#include "../../Common/WorkshopHud.h"
#include "../../Object/Maps/CanalActor.h"

#include <d3d11.h>
#include <stdexcept>
#include <cmath>

#include "../../Utility/Utility.h"

#include "../../Application/Application.h"

#include "../../Manager/TimeScale/TimeScale.h"
#include "../../Manager/Input/InputManager.h"
#include "../../Manager/Sound/SoundManager.h"
#include "../../Manager/Font/FontManager.h"
#include "../../Manager/Shader/ShaderResourceManager.h"

#include "../../Manager/Camera/FollowRemote/FollowRemoteCamera.h"

#include "../../Manager/Camera/CameraEvent/GameStartCameraEvent/GameStartCameraEvent.h"

#include "../SceneManager.h"

#include "../ActorUseDefine.h"

#include "../Common/PostEffect/CRTPostEffect/CRTPostEffect.h"
#include "../Common/PostEffect/FocusLinesPostEffect/FocusLinesPostEffect.h"
#include "../Common/PostEffect/MenacingPostEffect/MenacingPostEffect.h"
#include "../Common/PostEffect/PurpleFlamePostEffect/PurpleFlamePostEffect.h"
#include "../Common/PostEffect/DamageFlashPostEffect/DamageFlashPostEffect.h"


#include "../../Object/Maps/CityMap.h"
#include "../../Object/Npc/Residents.h"
#include "../../Object/Common/Collider/BoxCollider.h"
#include "../../Object/Maps/CityCollisionActor.h"

#include	"../../Object/Common/DebugObject/BoxDebugObject.h"
#include "../../Object/Common/DebugObject/IceBoxDebugObject.h"
#include "../../Object/Common/DebugObject/SphereDebugObject.h"
#include "../../Object/Common/DebugObject/CapsuleDebugObject.h"
#include "../../Object/Common/DebugObject/MeshDebugObject.h"

#include "../../Object/CameraCollOperator/CameraPointCollOperator.h"
#include "../../Object/CameraCollOperator/CameraLineCollOperator.h"

#include "../../Object/TestObject/TestObject.h"
#include "../../Object/Pendulum/Pendulum.h"
#include "../../Object/TestObject/TestBoxObject.h"

#include "../../Object/GoalArea/GoalArea.h"

#include "../../Object/Player/Player.h"

#include "../../Manager/Collision/CollisionManager.h"
#include <cstdlib>
#include <cstring>

namespace {
    // Movable for broad-phase updates, with no dynamic body for the solver to displace.
    class MovingDeck final : public ActorBase {
    public:
        explicit MovingDeck(const CityMap::Platform& p) {
            SetColliderMobility(COLLIDER_MOBILITY::Movable);
            SetPos(p.center);
            if (p.floating) trans.rotation = p.orientation;
            AddCollider(new BoxCollider(COLLIDER_TAG::Stage, p.size));
        }
        void Load() override {}
    };
}

GameScene::~GameScene() = default;

bool GameScene::LessonRecording()
{
    for (int i=1;i<__argc;++i) if (!std::strcmp(__argv[i],"--record-lessons")) return true;
    return false;
}

bool GameScene::RideTestRequested()
{
    for (int i = 1; i < __argc; ++i)
        if (std::strcmp(__argv[i], "--harbour-test") == 0) return true;
    return false;
}

bool GameScene::HdOpeningRequested()
{
    for (int i=1; i<__argc; ++i)
        if (std::strcmp(__argv[i], "--hd-opening")==0) return true;
    return false;
}

bool GameScene::BenchmarkRequested()
{
    for (int i = 1; i < __argc; ++i)
        if (std::strcmp(__argv[i], "--canal-benchmark") == 0) return true;
    return false;
}

GameScene::GameScene() :
	SceneBase(),

	map(nullptr)
{
}

void GameScene::SubPostLoad(void)
{
	Snd::GetIns().ChangeScene("Game");

	ShaderResourceManager::GetIns().CreatePixelShader(PIXEL_SHADER_TYPE::Default);
	ShaderResourceManager::GetIns().CreatePixelShader(PIXEL_SHADER_TYPE::SkyBox);

	ShaderResourceManager::GetIns().CreateVertexShader(VERTEX_SHADER_TYPE::Default1Frame);
	ShaderResourceManager::GetIns().CreateVertexShader(VERTEX_SHADER_TYPE::RimLight1Frame);

	enum class Stage { CanalBend, CanalCity, Tutorial };
    Stage stage = BenchmarkRequested() || RideTestRequested() ? Stage::CanalCity : Stage::CanalBend;
    for (int i = 1; i < __argc; ++i) {
        const std::string arg = __argv[i];
        if (arg == "--tutorial") stage = Stage::Tutorial;
        else if (arg == "--harbour") stage = Stage::CanalCity;
        else {
            for (int scale : {1, 2, 4, 8}) {
                const std::string flag = scale == 1 ? "--canal-perf" : "--canal-perf-" + std::to_string(scale) + "x";
                if (flag == arg) {
                    stage = Stage::CanalCity;
                    renderScale = scale;
                }
            }
        }
    }
    daylight = stage == Stage::CanalBend;
    canalPerf = stage == Stage::CanalCity;
    const bool tutorial = stage == Stage::Tutorial;
    if (stage == Stage::CanalBend)
        playerStart = Vector3(-1710.0f, 82.5f, -11639.0f); // Unity PlayerStart (115.36, 0.55, 17.66)
    if (canalPerf) playerStart = Vector3(-3435.29235f, 82.5f, -1887.20528f);
    const std::string root = canalPerf ? "../ResourceEdit/OptionalData/Maps/CanalCity_PerfTest" :
        tutorial ? "../ResourceEdit/OptionalData/Maps/TutorialStage01" : "Data/Maps/CanalBend";
    const std::string variant = renderScale == 1 ? "Static" : "Render" + std::to_string(renderScale) + "x";
    const bool playCity = canalPerf && renderScale == 1 && !BenchmarkRequested();
    const std::string path = root + (playCity ? "/CityMap.Play.json" :
        canalPerf ? "/CityMap.Perf" + variant + ".json" : "/CityMap.json");
    if (canalPerf && BenchmarkRequested()) {
        std::ifstream input(root + "/BenchmarkRoute.txt");
        Vector3 point;
        while (input >> point.x >> point.y >> point.z) route.push_back(point);
        if (route.size() != 1000) throw std::runtime_error("Invalid CanalCity benchmark route");
    }
    map = new CityMap();
	if (!map->Load(path, root)) {
		throw std::runtime_error("Failed to load " + path);
	}
	if (stage == Stage::CanalBend) {
        if (!map->LoadDrives(root + "/Drives.txt"))
            throw std::runtime_error("Invalid CanalBend motion data");
        if (std::ifstream(root + "/TutorialRoute.txt")) {
            map->LoadTutorialRoute(root + "/TutorialRoute.txt");
            map->LoadMarketRelay(root + "/TutorialMarket.txt");
        } else map->LoadMarketRelay(root + "/MarketRelay.txt");
        map->AdvanceMotion(0);
        for (const auto& placement : map->Residents()) {
            auto* npc = CreateResident(placement.type,placement.feet,placement.yaw);
            if (!npc) throw std::runtime_error("Unknown NPC: " + placement.type);
            for (const auto& point : placement.route) npc->AddWalkPoint(point.feet,point.yaw);
            AddActor(npc);
            residents.push_back(npc);
        }
        for (size_t i = 0; i < map->DriveCount(); ++i)
            if (map->HasActor(i)) {
                auto* actor = new CanalActor(*map, i);
                AddActor(actor);
                for (const auto& deck : map->Platforms())
                    if (deck.drive == i) platforms.push_back(actor);
            }
    }
    for (const auto& p : map->Platforms()) {
        if (!p.floating) continue;
        auto* deck = new MovingDeck(p);
        deck->SetPos(p.center + map->PlatformOffset(p.drive));
        platforms.push_back(deck);
        AddActor(deck);
    }
    AddActor(new CityCollisionActor(*map));

    // CanalBend already includes the harbour.
    if (playCity) {
        const std::string port = "../ResourceEdit/OptionalData/Maps/SouthHarbour";
        harbour = std::make_unique<CityMap>();
        if (!harbour->Load(port + "/CityMap.json", port) || !harbour->LoadDrives(port + "/Drives.txt"))
            throw std::runtime_error("Failed to load SouthHarbour");
        AddActor(new CityCollisionActor(*harbour));
        for (const auto& p : harbour->Platforms()) {
            auto* deck = new MovingDeck(p);
            platforms.push_back(deck);
            AddActor(deck);
        }
        if (RideTestRequested()) {
            rideFrame = 0;
            rideLog.open("x64/HarbourRide.csv");
            rideLog << "frame,x,y,z,deck\n";
        }
        for (int i = 1; i < __argc; ++i)
            if (std::strcmp(__argv[i], "--harbour") == 0)
                playerStart = Vector3(-429, 100, -11470);
    }

	GoalArea* goal = new GoalArea();
	AddActor(goal);
	goal->SetPos(stage == Stage::CanalBend ? Vector3(7321.6938f, 1396.5f, -171.384935f) :
        canalPerf ? Vector3(7321.6938f, 442.5f, -171.384935f) : Vector3(-864.0f, 817.5f, 12112.0f));

#pragma region テストオブジェクト

	const Quaternion pendulumYaw = Quaternion::FromRotationY(DX_PI_F * 0.5f);
	for (PendulumDefinition definition : map->GetPendulums()) {
		if (tutorial) definition.rotation = pendulumYaw * definition.rotation;
		AddActor(new Pendulum(definition));
	}

#pragma endregion

	AddActor(new Player(playerStart));
}

void GameScene::SubPreInit(void)
{
    if (!map->ValidateLoadedModels() || (harbour && !harbour->ValidateLoadedModels())) {
        throw std::runtime_error("Failed to finish loading map models.");
    }
}

namespace {
    constexpr int ShadowSize = 2048;
    constexpr int FarSize = 1536;
    constexpr float FarWidth = 27300.f;
    constexpr float ShadowWidth = 9600.0f; // 64 metres
    constexpr int SunTexture = 8, DaylightSlot = 5;
    struct SwimWaves {
        float x,z,y,count;
        struct Ring { float x,z,age,power; } rings[16];
    };
    struct DaylightParams {
        MATRIX sunVP;
        VECTOR toSun;
        float materialMode;
        VECTOR eye;
        float debugView;
        float resolution, bias, normalOffset, strength;
        MATRIX farVP, cameraVP;
        float seconds, width, height, farSize;
        float fogStart, fogEnd, fogStrength, saturation;
        VECTOR komaPosition;
        float komaPower;
    };
    static_assert(sizeof(DaylightParams) == 288);

    // どちらの深度も赤成分に保存する。背景はゼロで表す。
    void ClearDepthTarget()
    {
        int r,g,b,a;
        GetBackgroundColor(&r,&g,&b,&a);
        SetBackgroundColor(0,0,0,0);
        ClearDrawScreen();
        SetBackgroundColor(r,g,b,a);
    }

    int CreateDepthTarget(int width, int height)
    {
        const int fp = GetDrawValidFloatTypeGraphCreateFlag();
        const int bits = GetCreateGraphChannelBitDepth();
        const int channels = GetCreateDrawValidGraphChannelNum();
        const int z = GetDrawValidGraphCreateZBufferFlag();
        SetDrawValidGraphCreateZBufferFlag(TRUE);
        SetDrawValidFloatTypeGraphCreateFlag(TRUE);
        SetCreateGraphChannelBitDepth(32);
        SetCreateDrawValidGraphChannelNum(1);
        const int handle = MakeScreen(width, height, FALSE);
        SetCreateDrawValidGraphChannelNum(channels);
        SetCreateGraphChannelBitDepth(bits);
        SetDrawValidFloatTypeGraphCreateFlag(fp);
        SetDrawValidGraphCreateZBufferFlag(z);
        return handle;
    }
}

namespace {
    // Keep the full-resolution refraction and reflection source on the GPU.
    bool CopyWaterBackground(int destination)
    {
        auto* context = (ID3D11DeviceContext*)GetUseDirect3D11DeviceContext();
        if (context) {
            auto* src = (ID3D11Texture2D*)GetGraphID3D11Texture2D(GetDrawScreen());
            auto* dst = (ID3D11Texture2D*)GetGraphID3D11Texture2D(destination);
            if (src && dst && src != dst) {
                D3D11_TEXTURE2D_DESC a{}, b{};
                src->GetDesc(&a);
                dst->GetDesc(&b);
                if (a.Width == b.Width && a.Height == b.Height && a.Format == b.Format &&
                    a.SampleDesc.Count == 1 && b.SampleDesc.Count == 1 &&
                    b.Usage == D3D11_USAGE_DEFAULT && RenderVertex() == 0) {
                    context->CopySubresourceRegion(dst,0,0,0,0,src,0,nullptr);
                    return true;
                }
            }
        }
        return GetDrawScreenGraph(0,0,App::SCREEN_SIZE_X,App::SCREEN_SIZE_Y,destination,FALSE) == 0;
    }
}


void GameScene::SubPostInit(void)
{
    // SceneManagerにGameSceneが登録された後にイベントを開始する。
    // Load中のCreateCamera()から開始するとGetScene()が旧シーンを返す。
    if (daylight) {
        if (!residents.empty())
            ShaderResourceManager::GetIns().CreateVertexShader(VERTEX_SHADER_TYPE::Default4Frame);
        komaModel = MV1LoadModel("Data/Model/Koma/KomaModel.mv1");
        if (komaModel >= 0) {
            komaWheel = MV1SearchFrame(komaModel,"Flywheel");
            komaIdle = MV1LoadModel("Data/Model/Koma/Animation/Idle.mv1");
            if (komaIdle >= 0) komaTrack = MV1AttachAnim(komaModel,0,komaIdle);
            if (komaTrack >= 0) komaLength = MV1GetAttachAnimTotalTime(komaModel,komaTrack);
        }
        wheelClank = LoadSoundMem("Data/Sound/WheelClank.wav");
        wheelClear = LoadSoundMem("Data/Sound/WheelClear.wav");
        wheelLock = LoadSoundMem("Data/Sound/WheelLock.wav");
        ShaderResourceManager::GetIns().CreateVertexShader(VERTEX_SHADER_TYPE::Default8Frame);
        ShaderResourceManager::GetIns().CreatePixelShader(PIXEL_SHADER_TYPE::SSAO);
        ShaderResourceManager::GetIns().CreatePixelShader(PIXEL_SHADER_TYPE::SceneFinish);
        ShaderResourceManager::GetIns().CreatePixelShader(PIXEL_SHADER_TYPE::Water);
        ShaderResourceManager::GetIns().CreatePixelShader(PIXEL_SHADER_TYPE::SunDepth);
        ShaderResourceManager::GetIns().CreatePixelShader(PIXEL_SHADER_TYPE::CameraDepth);
        finishBuffer = CreateShaderConstantBuffer(48);
        waveBuffer = CreateShaderConstantBuffer(sizeof(SwimWaves));
        for (int& screen : glow) screen = MakeScreen(App::SCREEN_SIZE_X/4,App::SCREEN_SIZE_Y/4,FALSE);
        opaqueCopy = MakeGraph(App::SCREEN_SIZE_X,App::SCREEN_SIZE_Y);
        farDepth = CreateDepthTarget(FarSize,FarSize);
        daylightBuffer = CreateShaderConstantBuffer(sizeof(DaylightParams));
        faceBuffer = CreateShaderConstantBuffer(32);
        sunDepth = CreateDepthTarget(ShadowSize, ShadowSize);
        cameraDepth = CreateDepthTarget(App::SCREEN_SIZE_X, App::SCREEN_SIZE_Y);
        ssaoBuffer = CreateShaderConstantBuffer(16);
    }
    const Vector3& goalPos = ActorSerch<GoalArea>(actors)->GetTrans().pos;

    if (!route.empty() || rideFrame >= 0) return;
    if (daylight && map->WorkshopStart(playerStart)) {
        constexpr float yaw = -DX_PI_F*.5f;
        if (map->HasApproach()) approach = Approach::Basics;
        ActorSerch<Player>(actors)->ResetRelay(playerStart,yaw);
        static_cast<FollowRemoteCamera*>(camera)->SnapBehind(yaw);
        if (LessonRecording() && map->HasCommute()) {
            for(auto* actor:actors) if(auto* a=dynamic_cast<CanalActor*>(actor)){
                if(a->DriveIndex()==map->shuttle) recording.deck=a;
                if(a->DriveIndex()==map->cart) recording.cart=a;
                if(a->DriveIndex()==map->hoist) recording.lift=a;
            }
            recording.full=MakeGraph(App::SCREEN_SIZE_X,App::SCREEN_SIZE_Y);
            recording.scaled=MakeScreen(896,504,FALSE);
            if (recording.full<0 || recording.scaled<0 || !recording.deck || !recording.cart || !recording.lift ||
                !std::ofstream("../ResourceEdit/LessonFrames/events.txt"))
                throw std::runtime_error("Check the route and ResourceEdit/LessonFrames before recording");
            approach=Approach::Arrived;
            Player::isFirstCameraEvent=false;
            return;
        }
        if (komaModel>=0 && map->HasApproach()) {
            auto* hero=ActorSerch<Player>(actors);
            wakeEyes[0]=MV1SearchFrame(komaModel,"Eye.L");
            wakeEyes[1]=MV1SearchFrame(komaModel,"Eye.R");
            wake.sound=LoadSoundMem("Data/Sound/KomaWake.wav");
            wake.active=true;
            Player::isFirstCameraEvent=true;
            if (HdOpeningRequested()) {
                hdHero = MV1LoadModel("../ResourceEdit/PlayerModel/HD/PlayerHD.mv1");
                if (hdHero >= 0) hdMotion = MV1LoadModel("../ResourceEdit/PlayerModel/HD/Animation/KomaWake.mv1");
                if (hdMotion >= 0) hdTrack = MV1AttachAnim(hdHero,0,hdMotion);
                if (hdTrack >= 0) {
                    // 表情用バッファが確保できなくてもHD表示は維持する。
                    
                    hero->SetWakeModel(hdHero,faceBuffer);
                }
                else printfDx("HD opening unavailable - using standard model\n");
            }
            hero->WakePose(0);
            PoseWake(hero);
            camera->StartEvent(new KomaWakeCameraEvent(wake));
        }
        return;
    }
    camera->StartEvent(
        new GameStartCameraEvent(
            GameStartCameraEvent::LookAt,
            goalPos + Vector3(600, 600, 600),
            goalPos,
            camera->GetFov(),
            100.0f,
            150.0f
        )
    );
}

void GameScene::SubPreUpdate()
{
    if (daylight) {

        auto* player = ActorSerch<Player>(actors);
        if (player) {
            float surface=0;
            const bool inside=map->RiverSurface(player->GetTrans().pos,surface);
            player->SetRiver(inside && !wake.active && !greeting.active,surface);
        }
        if (player && !wake.active && !greeting.active && !camera->IsEvent() && !Player::isFirstCameraEvent)
            for (auto* npc : residents) npc->AdvanceWalk(TimeScale::Get()/60.f,player->GetTrans().pos);
        if (wake.active) UpdateWake(player);
        else if (greeting.active) UpdateGreeting(player);
        if (approach!=Approach::Arrived && player && !Player::isFirstCameraEvent && !camera->IsEvent())
            UpdateApproach(player);
        else lastBasicsTick=0;
        nearBench = player && !Player::isFirstCameraEvent && relayGate < 0 &&
            !camera->IsEvent() && map->AtWorkbench(player->GetTrans().pos);
        if (!nearBench) logOpen = false;
        else if (Input::GetIns().GetInfo(KEY_TYPE::WorkshopLog).down) {
            if (logOpen) map->InspectWheel(player->GetTrans().pos);
            logOpen = !logOpen;
        }
    }
    waveTime += TimeScale::Get()/60.f;
    map->AdvanceMotion(TimeScale::Get());
    if (daylight) UpdateWheelJob(ActorSerch<Player>(actors));
    if (!map->Platforms().empty()) {
        Player* rider = ActorSerch<Player>(actors);
        for (size_t i = 0; i < map->Platforms().size(); ++i) {
            const bool riding = rider && rider->GroundActor()==platforms[i] && rider->GetPhysicsBody()->GetVelocity().y<=.01f;
            const auto& deck = map->Platforms()[i];
            const auto next = deck.center + map->PlatformOffset(deck.drive);
            if (riding) rider->SetPos(rider->GetTrans().pos + (next - platforms[i]->GetTrans().pos));
            if (deck.floating) platforms[i]->SetPos(next);
        }
    }
    if (harbour) {
        Player* rider = ActorSerch<Player>(actors);
        harbourSeconds += TimeScale::Get() / 60.0;
        harbour->Animate(harbourSeconds);
        for (size_t i = 0; i < platforms.size(); ++i) {
            auto* deck = platforms[i];
            const auto& p = harbour->Platforms()[i];
            const auto next = p.center + harbour->PlatformOffset(p.drive);
            if (rider->GroundActor() == deck && rider->GetPhysicsBody()->GetVelocity().y <= 0.01f)
                rider->SetPos(rider->GetTrans().pos + (next - deck->GetTrans().pos));
            deck->SetPos(next);
        }
        if (rideFrame == 1630) rider->GetPhysicsBody()->SetVelocity(Vector3::Yonly(20.0f));
        if (rideFrame == 0 || rideFrame == 480 || rideFrame == 1710) {
            // Drop onto the pier lift, empty flatcar and station lift in turn.
            const Vector3 target = rideFrame == 0 ? Vector3(123.9f,-.125f,18.79f)
                : rideFrame == 480 ? Vector3(140.f,13.7f,-10.75f) : Vector3(125.f,2.30f,-4.f);
            const auto center = (target - Vector3(125,0,100))*150 + Vector3(-264,0,712);
            for (size_t i=0; i<platforms.size(); ++i) {
                const auto& p = harbour->Platforms()[i];
                if ((p.center-center).Length() > 1) continue;
                rider->SetPos(platforms[i]->GetTrans().pos + Vector3::Yonly(p.size.y*.5f + 86));
                rider->GetPhysicsBody()->SetVelocity(Vector3(0));
            }
        }
    }
    if (route.empty()) return;
    Player* player = ActorSerch<Player>(actors);
    player->SetPos(route[routeFrame < 0 ? 0 : routeFrame]);
    player->GetPhysicsBody()->SetVelocity(Vector3(0.0f));
}

void GameScene::UpdateWake(Player* player)
{
    const auto now=GetTickCount64();
    const float old=wake.time;
    if (wake.last) wake.time+=(std::min)(.10f,float(now-wake.last)*.001f);
    wake.last=now;
    if (old>.15f && Input::GetIns().GetInfo(KEY_TYPE::WorkshopLog).down)
        wake.time=KomaWakeShot::duration;
    if (old<2.72f && wake.time>=2.72f && wake.time<3 && wake.sound>=0)
        PlaySoundMem(wake.sound,DX_PLAYTYPE_BACK);
    if (wake.time>=KomaWakeShot::duration) {
        wake.active=false;
        if (wake.sound>=0) StopSoundMem(wake.sound);
        player->SetWakeModel(-1);
        player->WakePose(-1);
        for (int eye : wakeEyes) if (eye>=0) MV1ResetFrameUserLocalMatrix(komaModel,eye);
        komaReady=false;
        camera->EndEvent();
        for (const auto* npc : residents) {
            if (!dynamic_cast<const Grocer*>(npc) || !npc->HasModel()) continue;
            greeting.hero=player->GetTrans().pos;
            greeting.shop=npc->GetTrans().pos;
            const auto delta=greeting.shop-greeting.hero;
            if (std::hypot(delta.x,delta.z)<150.f || delta.Length()>2400.f) continue;
            greeting.time=0;
            greeting.last=now;
            greetingSpeaker=npc;
            greeting.active=true;
            player->GreetingPose(0);
            camera->StartEvent(new GreetingCameraEvent(greeting));
            break;
        }
        return;
    }
    player->WakePose(wake.time);
    if (hdTrack >= 0) {
        // 背面まで引いたところで通常モデルへ。再読み込みは行わない。
        if (wake.time >= 12.5f) player->SetWakeModel(-1);
        else MV1SetAttachAnimTime(hdHero,hdTrack,wake.time*60.f);
    }
}

void GameScene::PoseWake(Player* player)
{
    const float t=wake.time;
    auto e=[t](float a,float b){return KomaWakeShot::ease(t,a,b);};
    wake.world=player->GetTrans().GetWorldMatrix();
    // 掌に乗せた状態から離陸、振り返ってから定位置に移る
    float rise=e(5.18f,6.54f), drift=e(5.92f,7.35f), settle=e(9.6f,12.8f);
    float x=.135f+.145f*rise-.76f*drift-.084f*settle;
    float y=1.334f+.025f*e(4.9f,6.3f)+.293f*rise-.206f*settle+.489f*(e(9.8f,11.06f)-e(11.29f,12.73f))+
        .046f*rise*std::sin((t-6.3f)*2.6f);
    float z=-.479f-.086f*rise+.18f*drift+.385f*settle;
    wake.bot=wake.point(x,y,z);
    const float power=e(3.83f,4.16f);
    if (komaLength>0) MV1SetAttachAnimTime(komaModel,komaTrack,
        std::fmod((std::max)(0.f,t-4.05f)*.5f,1.f)*komaLength);
    for (int i : wakeEyes) if (i>=0) {
        const float open=power*(1-.94f*(e(4.44f,4.52f)-e(4.54f,4.66f)));
        MATRIX base=MV1GetFrameBaseLocalMatrix(komaModel,i);
        MV1SetFrameUserLocalMatrix(komaModel,i,MMult(MGetScale(VGet(.001f+.999f*power,1,.001f+.999f*open)),base));
        if (t>4.7f) MV1ResetFrameUserLocalMatrix(komaModel,i);
    }
    if (komaWheel>=0) {
        float dt=(std::max)(0.f,t-3.06f);
        float angle=.43f-.91f*e(2.72f,3.06f)-DX_PI_F*dt-7.6f*(1-std::exp(-1.65f*dt));
        MV1SetFrameUserLocalMatrix(komaModel,komaWheel,
            MMult(MGetRotY(angle),MV1GetFrameBaseLocalMatrix(komaModel,komaWheel)));
    }
    float tilt=.12f*power*std::sin((t-4)*5)*std::exp(-.55f*(t-4))+.085f*rise*std::sin(4*t);
    float yaw=-1.02f+.86f*e(6.6f,7.75f)-.68f*e(8.15f,9.55f)+.84f*e(9.7f,11.9f);
    float scale=t<6.83f ? .74f : 1.2f;
    MATRIX mat=MMult(MGetScale(VGet(scale,scale,scale)),MGetRotZ(tilt));
    mat=MMult(mat,MGetRotY(DX_PI_F*.5f+yaw));
    MV1SetMatrix(komaModel,MMult(mat,MGetTranslate(wake.bot.ToVECTOR())));
    komaReady=true;
}

void GameScene::UpdateGreeting(Player* player)
{
    const auto now=GetTickCount64();
    greeting.time+=(std::min)(.1f,float(now-greeting.last)*.001f);
    greeting.last=now;
    const float t=greeting.time;
    const float home=-DX_PI_F*.5f;
    if (t>=MorningGreeting::duration || (t>.15f && Input::GetIns().GetInfo(KEY_TYPE::WorkshopLog).down)) {
        greeting.active=false;
        greetingSpeaker=nullptr;
        player->GreetingPose(-1);
        player->FaceDuringEvent(home);
        camera->EndEvent();
        return;
    }
    player->GreetingPose(t);
    const auto d=greeting.shop-greeting.hero;
    const float turn=KomaWakeShot::ease(t,.18f,1.08f)-KomaWakeShot::ease(t,13.22f,14.35f);
    player->FaceDuringEvent(home+std::remainder(std::atan2(d.x,d.z)-home,2*DX_PI_F)*turn);
}

void GameScene::DrawGreeting() const
{
    using namespace WorkshopHud;
    const float t=greeting.time;
    const int w=App::SCREEN_SIZE_X,h=App::SCREEN_SIZE_Y;
    const int bar=int(h*.092f*(1-KomaWakeShot::ease(t,13.65f,14.58f)));
    DrawBox(0,0,w,bar,0x07161b,TRUE);
    DrawBox(0,h-bar,w,h,0x07161b,TRUE);
    if (t<13.65f)
        label(w-158,(bar-21)/2,Input::GetIns().LastInputKinds()?"Y   スキップ":"F   スキップ",muted,FontKinds::HudSmall);
    struct Line { float begin,end; const char* speaker; const char* text; };
    static const Line lines[]={
        {.12f,3.38f,"青果店主","おーい！　この前は荷揚げ機を直してくれて、ありがとな！"},
        {3.38f,6.1f,"青果店主","今朝もリンゴがどっさりだ。あれ、親方は？"},
        {6.1f,9.28f,"整備士","出張です！　今日から工房は、僕ひとりで……"},
        {9.28f,10.15f,"コマ","ピピッ！"},
        {10.15f,11.65f,"整備士","……ごめん、ふたりで！"},
        {11.65f,13.65f,"青果店主","ははっ、そりゃ心強い！"}
    };
    for (const auto& line : lines) {
        if (t<line.begin || t>=line.end) continue;
        const float a=KomaWakeShot::ease(t,line.begin,line.begin+.1f)*(1-KomaWakeShot::ease(t,line.end-.1f,line.end));
        SetDrawBlendMode(DX_BLENDMODE_ALPHA,int(255*a));
        const int name=width(line.speaker,FontKinds::HudBody);
        const int x=(w-width(line.text,FontKinds::HudTitle)-name-40)/2;
        const int y=h-(bar+37)/2;
        label(x,y+3,line.speaker,gold,FontKinds::HudBody);
        DrawBox(x+name+19,y+3,x+name+21,y+28,teal,TRUE);
        label(x+name+40,y,line.text,paper,FontKinds::HudTitle);
        SetDrawBlendMode(DX_BLENDMODE_NOBLEND,0);
        break;
    }
}

void GameScene::DrawWake() const
{
    using namespace WorkshopHud;
    const float t=wake.time;
    auto e=[t](float a,float b){return KomaWakeShot::ease(t,a,b);};
    const int w=App::SCREEN_SIZE_X,h=App::SCREEN_SIZE_Y;
    const int bar=int((h*71.f/810.f)*(1-e(11.82f,13.35f)));
    DrawBox(0,0,w,bar,0x07161b,TRUE);
    DrawBox(0,h-bar,w,h,0x07161b,TRUE);
    auto line=[&](float a,float b,const char* text) {
        if(t<a || t>b) return;
        const float k=e(a,a+.16f)*(1-e(b-.16f,b));
        SetDrawBlendMode(DX_BLENDMODE_ALPHA,int(255*k));
        const auto font=FontKinds::HudTitle;
        const int x=(w-width(text,font))/2;
        int y=h-(h*71/810+37)/2+int((1-k)*5);
        label(x-78,y+3,"コマ",gold,FontKinds::HudBody);
        DrawBox(x-21,y+3,x-19,y+28,teal,TRUE);
        label(x,y,text,paper,font);
        SetDrawBlendMode(DX_BLENDMODE_NOBLEND,0);
    };
    line(4.18f,5.62f,"……ん……？");
    line(5.76f,7.76f,"あっ！　おはよう！");
    line(7.87f,9.75f,"いけない、もうこんな時間だ！");
    line(9.85f,12.42f,"早く工房に行こう！　今日のお仕事が待ってるよ！");
    if(t<11.65f) {
        SetDrawBlendMode(DX_BLENDMODE_ALPHA,175);
        label(w-158,(h*71/810-21)/2,Input::GetIns().LastInputKinds()?"Y   スキップ":"F   スキップ",muted,FontKinds::HudSmall);
    }
    if(t<.92f) {
        SetDrawBlendMode(DX_BLENDMODE_ALPHA,int(255*(1-e(.12f,.92f))));
        DrawBox(0,0,w,h,0x060f14,TRUE);
    }
    SetDrawBlendMode(DX_BLENDMODE_NOBLEND,0);
}

void GameScene::UpdateKoma(const Vector3& center, const Vector3& forward)
{
    // カメラの水平右方向に肩から少し離し、旋回時も主人公と重ならないようにする。
    const VECTOR right = greeting.active ? VGet(0,0,1) :
        camera->GetRotation().Rotate(Vector3(1,0,0)).ToVECTOR();
    const VECTOR target = VAdd(center.ToVECTOR(),VGet(49*right.x,43,49*right.z));
    const float yaw = std::atan2(forward.x,forward.z) + DX_PI_F;
    const float dt = TimeScale::Get();
    const VECTOR delta = VSub(target,komaPos);
    const float distance = VSize(delta);
    if (!komaReady || distance > 250.f) {
        komaPos = target;
        komaYaw = yaw;
        komaReady = true;
    } else {
        // 高速移動中の遅れを制限。復帰時は上の分岐で瞬時に合流。
        const float lag = (std::min)(distance*std::exp(-.18f*dt),32.f);
        if (distance > .001f) komaPos = VSub(target,VScale(delta,lag/distance));
        komaYaw += std::remainder(yaw-komaYaw,2*DX_PI_F)*(1-std::exp(-.12f*dt));
    }
    if (komaLength > 0)
        MV1SetAttachAnimTime(komaModel,komaTrack,std::fmod(waveTime*.5f,1.f)*komaLength);
    // MV1変換後に一周分の回転キーが消えるため、輪だけ待機周期に合わせて回す。
    if (komaWheel >= 0) {
        const MATRIX base = MV1GetFrameBaseLocalMatrix(komaModel,komaWheel);
        MV1SetFrameUserLocalMatrix(komaModel,komaWheel,MMult(MGetRotY(-waveTime*DX_PI_F),base));
    }
    VECTOR pos = komaPos;
    pos.y += 4.f*std::sin(waveTime*2.6f);
    float facing=komaYaw, pitch=0.f, roll=.055f*std::sin(waveTime*2);
    if (greeting.active) {
        const float t=greeting.time;
        const float look=KomaWakeShot::ease(t,9.03f,9.39f)-KomaWakeShot::ease(t,11.22f,11.69f);
        auto hop=[t](float start,float duration) {
            const float u=std::clamp((t-start)/duration,0.f,1.f);
            return 4.f*u*(1.f-u);
        };
        const float first=hop(9.28f,.42f), second=hop(9.72f,.39f);
        // Offset the rendered pose only, keeping the follow spring intact on skip.
        pos.x+=forward.x*24.f*look;
        pos.z+=forward.z*24.f*look;
        pos.y+=(center.y+49.f-pos.y)*look+14.f*first+11.f*second
            -3.f*hop(9.12f,.16f)-1.8f*hop(10.11f,.16f);
        const VECTOR eyes=VAdd(center.ToVECTOR(),VGet(16.f,62.f,17.f));
        const VECTOR d=VSub(eyes,pos);
        // Koma's eyes face local -Z.
        facing+=std::remainder(std::atan2(-d.x,-d.z)-facing,2*DX_PI_F)*look;
        pitch=std::atan2(d.y,std::hypot(d.x,d.z))*look;
        roll=roll*(1-look)+.12f*(first-second);
    }
    const MATRIX rotation = MMult(MMult(MGetRotZ(roll),MGetRotX(pitch)),MGetRotY(facing));
    MV1SetMatrix(komaModel,MMult(MMult(MGetScale(VGet(1.2f,1.2f,1.2f)),rotation),MGetTranslate(pos)));
}

void GameScene::SubPostUpdate(void)
{
    Player* player = ActorSerch<Player>(actors);
    if (rideFrame >= 0) {
        const auto& p = player->GetTrans().pos;
        int deck = -1;
        for (size_t i=0; i<platforms.size(); ++i)
            if (player->GroundActor()==platforms[i]) deck = static_cast<int>(i);
        rideLog << rideFrame << ',' << p.x << ',' << p.y << ',' << p.z << ',' << deck << '\n';
        if (++rideFrame == 2560) { rideLog.close(); App::GetIns().GameEnd(); }
    }
    if (player != nullptr && relayGate < 0 && player->GetTrans().pos.y < -1000.0f) {
        player->SetPos(playerStart);
        player->GetPhysicsBody()->SetVelocity(Vector3(0.0f));
    }
    if (daylight) UpdateWaterEffects(player);
    if (wake.active) PoseWake(player);
    else if (player && komaModel >= 0) {
        const auto& t = player->GetTrans();
        UpdateKoma(t.pos,t.rotation.Rotate(Vector3::Zonly(1)));
    }
    if (recording.full>=0) { StageLesson(player); return; }
    if (player && daylight && map->HasCommute() && relayGate<0 && !wake.active && !greeting.active &&
        !Player::isFirstCameraEvent && !camera->IsEvent() && !Input::GetIns().GetInfo(KEY_TYPE::End).down)
        CheckCommuteLesson(player);
	// ゲーム終了処理
	if (Input::GetIns().GetInfo(KEY_TYPE::End).down) {
		SceneManager::GetIns().ChangeSceneFade(SCENE_ID::Title);
	}

	//switch (ActorSerch<Player>(actors)->OnIcePostEffectSwitch()) {
	//case -1: { break; }
	//case 0: {
	//	RemovePostEffect<FocusLinesPostEffect>();
	//	RemovePostEffect<CRTPostEffect>();
	//	RemovePostEffect<MenacingPostEffect>();
	//	break;
	//}
	//case 1: {
	//	AddPostEffect(new FocusLinesPostEffect(1.5f, 18.0f, 100.0f));
	//	AddPostEffect(new CRTPostEffect(1.0f, 0.05f));
	//	AddPostEffect(new MenacingPostEffect(2.0f, 0.5f, 1.0f));
	//	break;
	//}
	//}

}

// 0 合成、1 高輝度抽出、2・3 縦横のぼかし、4 高さから法線を生成。
bool GameScene::ScreenPass(int src, int dst, int mode, int extra)
{
    if (src < 0 || dst < 0 || finishBuffer < 0) return false;
    const int ps = ShaderResourceManager::GetIns().GetPixelShader(PIXEL_SHADER_TYPE::SceneFinish);
    auto* data = static_cast<float*>(GetBufferShaderConstantBuffer(finishBuffer));
    int width = 0, height = 0;
    if (!data || ps < 0 || GetGraphSize(src,&width,&height) < 0 || width <= 0 || height <= 0) return false;
    data[0] = 1.f/width;
    data[1] = 1.f/height;
    data[2] = static_cast<float>(mode);
    data[3] = extra >= 0 ? .155f : 0;
    data[4] = fxaa ? 1.f : 0.f;
    data[5] = grading ? 1.f : 0.f;
    data[6] = .88f;
    data[7] = .96f;
    data[8] = mode==0 ? immersion : 0.f;
    data[9] = waveTime;
    data[10] = data[11] = 0.f;
    if (SetDrawScreen(dst) < 0) return false;
    ClearDrawScreen();
    const int filter = GetDrawMode();
    SetDrawMode(DX_DRAWMODE_BILINEAR);
    SetDrawBlendMode(DX_BLENDMODE_NOBLEND,0);
    UpdateShaderConstantBuffer(finishBuffer);
    SetShaderConstantBuffer(finishBuffer,DX_SHADERTYPE_PIXEL,DaylightSlot);
    SetUseTextureToShader(0,src);
    SetUseTextureToShader(1,extra);
    SetUsePixelShader(ps);
    PostEffectBase::DrawFullScreenPolygon();
    SetUsePixelShader(-1);
    SetUseTextureToShader(1,-1);
    SetUseTextureToShader(0,-1);
    SetShaderConstantBuffer(-1,DX_SHADERTYPE_PIXEL,DaylightSlot);
    SetDrawMode(filter);
    return true;
}

bool GameScene::FinishWorld(int src, int dst)
{
    if (!daylight || debugView) return false;
    // 視点の深さだけで水中表現を決め、画面上の操作案内は歪ませない。
    const auto eye=camera->GetPos();
    float surface=0;
    immersion=map->RiverSurface(eye,surface) ? std::clamp((surface-eye.y)/18.f,0.f,1.f) : 0.f;
    if (!(bloom || fxaa || grading || immersion>0)) return false;
    const bool glowReady = bloom && ScreenPass(src,glow[0],1)
        && ScreenPass(glow[0],glow[1],2) && ScreenPass(glow[1],glow[0],3);
    return ScreenPass(src,dst,0,glowReady ? glow[0] : -1);
}

void GameScene::BakeStoneNormals()
{
    static_assert(CityMap::StoneTypes == 4);
    const int target = GetDrawScreen();
    for (int i=0; i<CityMap::StoneTypes; ++i) {
        int src = map->StoneTexture(i), w = 0, h = 0;
        if (src < 0 || GetGraphSize(src,&w,&h) < 0 || w <= 0 || h <= 0) continue;
        int dst = MakeScreen(w,h,FALSE);
        if (dst < 0) continue;
        if (ScreenPass(src,dst,4)) stoneMaps[i] = dst;
        else DeleteGraph(dst);
    }
    SetDrawScreen(target);
    camera->Apply();
    bakedNormals = true;
}

void GameScene::DrawDaylight()
{
    auto& shaders = ShaderResourceManager::GetIns();
    const int vs = shaders.GetVertexShader(VERTEX_SHADER_TYPE::Default1Frame);
    const int ps = shaders.GetPixelShader(PIXEL_SHADER_TYPE::Default);
    const int sunPS = shaders.GetPixelShader(PIXEL_SHADER_TYPE::SunDepth);
    const int cameraPS = shaders.GetPixelShader(PIXEL_SHADER_TYPE::CameraDepth);
    const int waterPS = shaders.GetPixelShader(PIXEL_SHADER_TYPE::Water);
    auto* params = static_cast<DaylightParams*>(GetBufferShaderConstantBuffer(daylightBuffer));
    if (!params || vs < 0 || ps < 0) { map->Draw(); return; }

    // F6 太陽光の影、F7 深度・影・法線の表示切替、F8 接地陰影。
    const bool f6 = CheckHitKey(KEY_INPUT_F6) != 0, f7 = CheckHitKey(KEY_INPUT_F7) != 0;
    if (f6 && !shadowKey) shadows = !shadows;
    if (f7 && !viewKey) debugView = (debugView + 1) % 4;
    const bool f8 = CheckHitKey(KEY_INPUT_F8) != 0;
    if (f8 && !ssaoKey) ssaoEnabled = !ssaoEnabled;
    ssaoKey = f8;
    shadowKey = f6;
    viewKey = f7;

    const int keys[] = {KEY_INPUT_F1,KEY_INPUT_F2,KEY_INPUT_F3,KEY_INPUT_F4,KEY_INPUT_F5,KEY_INPUT_F9};
    bool* switches[] = {&farShadows,&bloom,&fxaa,&normalMapping,&waterEffects,&grading};
    for (int i=0; i<6; ++i) {
        const bool down = CheckHitKey(keys[i]) != 0;
        if (down && !effectKeys[i]) *switches[i] = !*switches[i];
        effectKeys[i] = down;
    }
    if (normalMapping && !bakedNormals) BakeStoneNormals();
    const VECTOR sun = VNorm(VGet(-.56f,1.0f,-.42f));
    const VECTOR eye = camera->GetPos().ToVECTOR();
    *params = { MGetIdent(), sun, 1, eye, static_cast<float>(debugView),
        ShadowSize, .00019f, 6.0f, 0, MGetIdent(), MMult(GetCameraViewMatrix(),GetCameraProjectionMatrix()),
        waveTime, App::SCREEN_SIZE_X, App::SCREEN_SIZE_Y, 0, 4200, 19500, .68f, .86f };
    auto bind = [&](int pixelShader) {
        UpdateShaderConstantBuffer(daylightBuffer);
        SetShaderConstantBuffer(daylightBuffer, DX_SHADERTYPE_PIXEL, DaylightSlot);
        MV1SetUseOrigShader(TRUE);
        SetUseVertexShader(vs);
        SetUsePixelShader(pixelShader);
    };
    auto reset = []() {
        SetUsePixelShader(-1);
        SetUseVertexShader(-1);
        MV1SetUseOrigShader(FALSE);
    };
    bool showResidents = false;
    for (auto* npc : residents) {
        const float time = npc == greetingSpeaker ? greeting.time : -1.f;
        showResidents |= npc->Prepare(eye,waveTime,time);
    }
    auto drawResidents = [&]() {
        SetUseVertexShader(shaders.GetVertexShader(VERTEX_SHADER_TYPE::Default4Frame));
        for (const auto* npc : residents) npc->DrawResident();
    };
    auto drawKoma = [&]() {
        SetUseVertexShader(shaders.GetVertexShader(VERTEX_SHADER_TYPE::Default8Frame));
        MV1DrawModel(komaModel);
    };
    auto* rigPlayer=ActorSerch<Player>(actors);
    const bool opening=wake.active && wake.time<12.5f;
    const bool facial=faceBuffer>=0 && rigPlayer && (rigPlayer->HasR15() || (opening && hdTrack>=0));
    if (facial) {
        const float t=opening ? wake.time : greeting.active ? greeting.time : fmodf(GetNowCount()*.001f,4.7f);
        auto e=[t](float a,float b){return KomaWakeShot::ease(t,a,b);};
        auto blink=[&](float start){return e(start,start+.075f)-e(start+.115f,start+.23f);};
        auto* f=static_cast<float*>(GetBufferShaderConstantBuffer(faceBuffer));
        f[0]=opening ? (.003f-.009f*e(5.97f,7.22f)+.0035f*e(8.35f,8.62f))*(1-e(9.34f,9.76f)) : 0;
        f[1]=opening ? -.004f+.007f*e(5.12f,6.5f)-.003f*e(8.6f,9.5f) : 0;
        f[2]=opening ? blink(5.46f)+blink(7.53f)+blink(9.42f) : blink(3.8f);
        f[3]=opening ? e(7.59f,8.32f)-e(9.65f,10.6f) : 0;
        if (greeting.active) {
            const float glance=e(9.26f,9.47f)-e(11.22f,11.69f);
            f[0]=.0035f*glance;
            f[1]=(-.002f+.004f*(e(9.72f,9.91f)-e(9.94f,10.11f)))*glance;
            f[2]=blink(3.19f)+blink(6.27f)+blink(9.43f)+blink(11.09f);
            f[3]=.58f*(e(5.94f,6.53f)-e(8.8f,9.36f))+e(10.06f,10.72f)-e(12.72f,13.42f);
        }
        rigPlayer->PrepareRig(faceBuffer,f);
        UpdateShaderConstantBuffer(faceBuffer);
    }
    auto drawPlayerDepth = [&](bool sunlight) {
        if (showResidents) drawResidents();
        if (komaReady) drawKoma();
        if (auto* player = ActorSerch<Player>(actors)) {
            const auto& t = player->GetTrans();
            const int model = player->DrawModelHandle();
            if (model >= 0 && (sunlight || player->GetDrawType() == ACTOR_DRAW_TYPE::Default)) {
                SetUseVertexShader(shaders.GetVertexShader(VERTEX_SHADER_TYPE::Default8Frame));
                MV1SetMatrix(model,t.GetWorldMatrix());
                if (facial) SetShaderConstantBuffer(faceBuffer,DX_SHADERTYPE_VERTEX,6);
                MV1DrawModel(model);
                if (facial) SetShaderConstantBuffer(-1,DX_SHADERTYPE_VERTEX,6);
            }
        }
    };
    auto drawCascade = [&](int screen, float width, int size, float lead, MATRIX& matrix) {
        if (screen < 0 || sunPS < 0) return false;
        const int target = GetDrawScreen();
        VECTOR center = VAdd(eye, VScale(camera->GetRotation().Rotate(Vector3::Zonly(1)).ToVECTOR(), lead));
        const bool distant = screen == farDepth;
        if (distant && farValid && VSize(VSub(center,cachedFarCenter)) < 1200.f) {
            matrix = cachedFarVP;
            return true;
        }
        // 影のちらつきを抑えるため、投影中心を影マップの画素単位に揃える。
        const VECTOR right = VNorm(VCross(VGet(0,1,0), VScale(sun,-1)));
        const VECTOR up = VCross(VScale(sun,-1),right);
        const float step = width / size;
        for (VECTOR axis : {right,up}) {
            const float coord = VDot(center,axis);
            center = VAdd(center,VScale(axis,roundf(coord/step)*step-coord));
        }
        if (SetDrawScreen(screen) == 0) {
            ClearDepthTarget();
            SetCameraNearFar(1, width*2.5f);
            SetupCamera_Ortho(width);
            SetCameraPositionAndTarget_UpVecY(VAdd(center,VScale(sun,width*1.25f)),center);
            matrix = MMult(GetCameraViewMatrix(),GetCameraProjectionMatrix());
            bind(sunPS);
            map->Draw(-1,distant ? CityMap::Pass::StaticSunDepth : CityMap::Pass::SunDepth);
            if (!distant) drawPlayerDepth(true);
            else {
                cachedFarCenter = center;
                cachedFarVP = matrix;
                farValid = true;
            }
            reset();
            SetDrawScreen(target);
            camera->Apply();
            return true;
        }
        return false;
    };
    if (shadows && drawCascade(sunDepth,ShadowWidth,ShadowSize,1600,params->sunVP)) {
        params->strength = .92f;
        if (farShadows && drawCascade(farDepth,FarWidth,FarSize,6750,params->farVP))
            params->farSize = FarSize;
    }
    bool cameraDepthReady = false;
    const bool drawWater = waterEffects && opaqueCopy >= 0 && waterPS >= 0;
    if (((ssaoEnabled && ssaoBuffer >= 0) || drawWater) && debugView == 0 && cameraDepth >= 0 && cameraPS >= 0) {
        const int target = GetDrawScreen();
        if (SetDrawScreen(cameraDepth) == 0) {
            ClearDepthTarget();
            camera->Apply();
            bind(cameraPS);
            map->Draw(-1,CityMap::Pass::CameraDepth);
            drawPlayerDepth(false);
            reset();
            SetDrawScreen(target);
            camera->Apply();
            cameraDepthReady = true;
        }
    }
    if (params->strength > 0 && SetUseTextureToShader(SunTexture,sunDepth) < 0)
        params->strength = 0;
    if (params->farSize > 0 && SetUseTextureToShader(7,farDepth) < 0)
        params->farSize = 0;
    bind(ps);
    const bool water = drawWater && cameraDepthReady;
    map->Draw(-1,water ? CityMap::Pass::DryCity : CityMap::Pass::Daylight,normalMapping ? stoneMaps : nullptr);
    reset();
    SetUseTextureToShader(7,-1);
    SetUseTextureToShader(SunTexture,-1);
    SetShaderConstantBuffer(-1,DX_SHADERTYPE_PIXEL,DaylightSlot);
    if (cameraDepthReady && ssaoEnabled && ssaoBuffer >= 0) {
        auto* aoParams = static_cast<float*>(GetBufferShaderConstantBuffer(ssaoBuffer));
        const int ps = ShaderResourceManager::GetIns().GetPixelShader(PIXEL_SHADER_TYPE::SSAO);
        if (aoParams && ps >= 0) {
            const MATRIX proj = GetCameraProjectionMatrix();
            aoParams[0] = 1 / proj.m[0][0];
            aoParams[1] = 1 / proj.m[1][1];
            aoParams[2] = 88.0f;
            aoParams[3] = 1.15f;
            UpdateShaderConstantBuffer(ssaoBuffer);
            SetShaderConstantBuffer(ssaoBuffer, DX_SHADERTYPE_PIXEL, DaylightSlot);
            SetUseTextureToShader(0,cameraDepth);
            SetUsePixelShader(ps);
            SetDrawBlendMode(DX_BLENDMODE_ALPHA,255);
            PostEffectBase::DrawFullScreenPolygon();
            SetDrawBlendMode(DX_BLENDMODE_NOBLEND,0);
            SetUsePixelShader(-1);
            SetUseTextureToShader(0,-1);
            SetShaderConstantBuffer(-1,DX_SHADERTYPE_PIXEL,DaylightSlot);
        }
    }
    if (params->strength > 0) SetUseTextureToShader(SunTexture,sunDepth);
    if (params->farSize > 0) SetUseTextureToShader(7,farDepth);
    // 水面には陰影を付けた川底を映す。縞模様を防ぐため、遮蔽計算を先に済ませる。
    if (water) {
        const bool ready = CopyWaterBackground(opaqueCopy) &&
            SetUseTextureToShader(9,opaqueCopy) == 0 && SetUseTextureToShader(10,cameraDepth) == 0;
        auto* waves=waveBuffer<0 ? nullptr : static_cast<SwimWaves*>(GetBufferShaderConstantBuffer(waveBuffer));
        if (waves) {
            waves->count=static_cast<float>(ripples.size());
            if (!ripples.empty()) {
                auto p=ripples.back().origin;
                waves->x=p.x; waves->z=p.z; waves->y=p.y;
            } else waves->x=waves->z=waves->y=0;
            int k=0;
            for (const auto& r:ripples) waves->rings[k++]={r.origin.x,r.origin.z,r.age,r.power};
            UpdateShaderConstantBuffer(waveBuffer);
            SetShaderConstantBuffer(waveBuffer,DX_SHADERTYPE_PIXEL,6);
        }
        bind(ready ? waterPS : ps);
        map->Draw(-1,CityMap::Pass::Water);
        SetShaderConstantBuffer(-1,DX_SHADERTYPE_PIXEL,6);
        reset();
        SetUseTextureToShader(9,-1);
        SetUseTextureToShader(10,-1);
    }
    SetShaderConstantBuffer(daylightBuffer,DX_SHADERTYPE_PIXEL,DaylightSlot);
    if (komaReady) {
        params->materialMode = 1;
        bind(ps);
        drawKoma();
        reset();
        SetShaderConstantBuffer(daylightBuffer,DX_SHADERTYPE_PIXEL,DaylightSlot);
    }
    params->materialMode = 2;
    if (showResidents) {
        bind(ps);
        drawResidents();
        reset();
    }
    // コマの描画後、主人公の接写だけに補助光を加える。引きの途中で通常光に戻す。
    if (wake.active) {
        params->materialMode += 1.f - KomaWakeShot::ease(wake.time,9.6f,12.5f);
        params->komaPosition = wake.bot.ToVECTOR();
        params->komaPower = KomaWakeShot::ease(wake.time,3.83f,4.16f);
    }
    UpdateShaderConstantBuffer(daylightBuffer);
}

void GameScene::UpdateWaterEffects(Player* player)
{
    const float dt = TimeScale::Get() / 60.f;
    if (dt <= 0) return;
    for (auto& r : ripples)
        r.age += dt;
    std::erase_if(ripples, [](const Ripple& r) { return r.age >= 1.45f; });
    for (auto& d : spray)
    {
        d.velocity.y -= 1460.f * dt;
        d.pos = VAdd(d.pos, VScale(d.velocity, dt));
    }
    std::erase_if(spray, [](const Spray& d) { return d.pos.y <= d.surface; });
    if (!player || !(player->Swimming() || player->WaterLaunch()))
    {
        stroke = -1;
        wakeDelay = 0;
        return;
    }
    const auto& tr = player->GetTrans();
    auto center = tr.pos.ToVECTOR();
    if (!map->RiverSurface(tr.pos, center.y)) return;
    auto forward = tr.rotation.Rotate(Vector3::Zonly(1)).ToVECTOR();
    auto right = VGet(forward.z, 0, -forward.x);
    auto random = [&]() {
        spraySeed = 1664525u * spraySeed + 1013904223u;
        return (spraySeed >> 8) * (1.f / 16777216.f);
    };
    auto burst = [&](VECTOR at, float power, int count, float spread) {
        at.y = center.y;
        if (ripples.size() >= 16) ripples.erase(ripples.begin());
        ripples.push_back({at, 0, power});
        // 水柱の外周に粒を散らす。小さい粒ほど高く舞い上がる。
        for (int i = 0; i < count && spray.size() < 256; ++i)
        {
            float a = 2 * DX_PI_F * (i + random()) / count;
            auto outward = VGet(cosf(a), 0, sinf(a));
            auto pos = VAdd(at, VScale(outward, spread * (.6f + .6f * random())));
            pos.y += 2;
            auto v = VScale(outward, (60 + random() * 145) * power);
            float size = random();
            v.y = (210 + random() * 210 + 115 * (1 - size)) * power;
            spray.push_back({pos, v, (1.5f + size * 3.5f) * sqrtf(power), center.y});
        }
    };
    if (player->WaterLaunch())
    {
        burst(center, .94f, 36, 21);
        stroke = -1;
        return;
    }
    if (stroke < 0)
    {
        const float hit = std::clamp(player->EntrySpeed() / 45.f, .24f, 1.f);
        burst(center, .62f + .87f * hit, static_cast<int>(38 + hit * 74), 29);
        burst(center, .56f + .36f * hit, 28, 14);
        wakeDelay = .20f;
    }
    int mode = player->SwimStroke();
    float frame = player->StrokeFrame();
    if (stroke != mode) previousStroke = frame;
    stroke = mode;
    wakeDelay -= dt;
    if (wakeDelay <= 0)
    {
        const bool fast = mode == 2;
        wakeDelay = fast ? .16f : mode == 1 ? .31f : .86f;
        auto tail = VSub(center, VScale(forward, fast ? 60.f : mode == 1 ? 26.f : 0.f));
        burst(tail, fast ? .60f : mode == 1 ? .39f : .26f, fast ? 8 : 0, 12);
    }
    // 実際の手首を水面へ投影。動作の切替やループを跨いでも各拍に一度だけ出す。
    auto passed = [&](float key) {
        return previousStroke <= frame ? previousStroke < key && frame >= key
                                       : key > previousStroke || key <= frame;
    };
    for (int side = 0; side < 2; ++side)
    {
        const bool fast = mode == 2;
        bool entry = passed(fast ? (side ? 24.f : 60.f) : mode == 1 ? (side ? 59.f : 11.f) : (side ? 92.f : 20.f));
        bool recovery = fast && passed(side ? 3.f : 39.f);
        if (!entry && !recovery) continue;
        if (wrists[side] < 0) wrists[side] = MV1SearchFrame(tr.model, side ? "RightHand" : "LeftHand");
        auto hand = VAdd(center, VScale(right, side ? 33.f : -33.f));
        if (wrists[side] >= 0)
        {
            auto local = VTransform(MV1GetFramePosition(tr.model, wrists[side]), MInverse(MV1GetMatrix(tr.model)));
            hand = VTransform(local, tr.GetWorldMatrix());
        }
        burst(hand,
              fast        ? (entry ? .82f : .62f)
              : mode == 1 ? .47f
                          : .22f,
              fast        ? (entry ? 19 : 12)
              : mode == 1 ? 6
                          : 0,
              6);
    }
    previousStroke = frame;
}

void GameScene::DrawSpray()
{
    if (spray.empty() || debugView) return;
    sprayMesh.clear();
    auto right = camera->GetRotation().Rotate(Vector3(1, 0, 0)).ToVECTOR();
    auto up = camera->GetRotation().Rotate(Vector3(0, 1, 0)).ToVECTOR();
    auto vertex = [&](VECTOR at, COLOR_U8 color) {
        VERTEX3D v{};
        v.pos = at;
        v.norm = VGet(0, 1, 0);
        v.dif = color;
        sprayMesh.push_back(v);
    };
    // カメラに向けた半透明の水滴を速度方向に伸ばし、一括描画する。
    for (const auto& d : spray)
    {
        float x = VDot(right, d.velocity), y = VDot(up, d.velocity);
        float speed = sqrtf(x * x + y * y);
        auto axis = speed < 1 ? up : VScale(VAdd(VScale(right, x), VScale(up, y)), 1.f / speed);
        auto across = speed < 1 ? right : VScale(VSub(VScale(right, y), VScale(up, x)), 1.f / speed);
        auto a = VScale(axis, d.radius + speed * .008f);
        auto b = VScale(across, d.radius);
        VECTOR edge[] = {VAdd(d.pos, a), VAdd(d.pos, b), VSub(d.pos, a), VSub(d.pos, b)};
        const float fade = std::clamp((d.pos.y - d.surface) / 9.f, 0.f, 1.f);
        auto rim = GetColorU8(115, 217, 247, static_cast<int>(48 * fade));
        auto shine = GetColorU8(247, 255, 255, static_cast<int>(240 * fade));
        for (int i = 0; i < 4; ++i)
        {
            vertex(d.pos, shine);
            vertex(edge[i], i == 0 ? shine : rim);
            vertex(edge[(i + 1) % 4], i == 3 ? shine : rim);
        }
    }
    int blend = 0, alpha = 0;
    GetDrawBlendMode(&blend, &alpha);
    int cull = GetUseBackCulling();
    SetUseBackCulling(FALSE);
    SetUseLighting(FALSE);
    SetWriteZBuffer3D(FALSE);
    SetDrawBlendMode(DX_BLENDMODE_ALPHA, 255);
    DrawPolygon3D(sprayMesh.data(), static_cast<int>(sprayMesh.size() / 3), -1, TRUE);
    SetDrawBlendMode(blend, alpha);
    SetWriteZBuffer3D(TRUE);
    SetUseLighting(TRUE);
    SetUseBackCulling(cull);
}

void GameScene::SubPostDraw()
{
    if (!daylight) return;
    SetUseTextureToShader(7,-1);
    SetUseTextureToShader(SunTexture,-1);
    SetShaderConstantBuffer(-1,DX_SHADERTYPE_PIXEL,DaylightSlot);
    DrawSpray();
}

// 通勤ルートの実演収録。配置は読み込んだ仕掛けを基準に決め、奪取・付与には通常の処理を使う。
void GameScene::StageLesson(Player* hero)
{
    auto& r = recording;
    const int frame = ++r.frame;
    // 集中中のパンも等速で収録し、先頭の２本だけ見渡す時間を長くする。
    const int shot = frame < 900 ? frame / 450 : 2 + (frame - 900) / 300;
    const int f = frame < 900 ? frame % 450 : (frame - 900) % 300;
    hero->recordingLesson = true;
    if (frame >= 1200)
    {
        App::GetIns().GameEnd();
        return;
    }
    const int clip = shot;
    auto world = [](Vector3 v) { return (v - Vector3(125, 0, 100)) * 150.f + Vector3(-264, 0, 712); };
    auto* subject = clip == 0 ? r.deck : clip == 1 ? r.cart : r.lift;
    const int action = shot < 2 ? 264 : 60;
    if (!f)
    {
        const auto origin = world(map->drives[subject->DriveIndex()].pivot);
        const float yaw = clip < 2 ? -DX_PI_F * .5f : 0.f;
        if (!clip) hero->ResetRelay(origin + Vector3(462, 86, 0), yaw);
        if (clip == 1) hero->SetPos(origin + Vector3(345, 86, -95));
        if (clip >= 2)
        {
            hero->ResetRelay(origin + Vector3(0, 86, -280), yaw);
            map->clocks[map->drives[map->hoist].group].seconds = 0;
        }
        static_cast<FollowRemoteCamera*>(camera)->SnapBehind(yaw);
        komaReady = false;
    }
    if (shot >= 2 && f < action) hero->SetMomentumTarget(subject);
    if (shot <= 1 && f == 36) hero->StartMomentumAim();
    if (hero->momentumAiming)
    {
        const auto v = subject->GetTrans().pos - camera->GetPos();
        float yaw = std::atan2(v.x, v.z), pitch = -std::atan2(v.y, std::hypot(v.x, v.z));
        if (shot < 2)
        {
            // 左右を見渡してから荷台・台車に狙いを定める。選択色は通常操作と同じ判定で出す。
            auto ease = [f](int a, int b) {
                const float t = std::clamp(float(f - a) / (b - a), 0.f, 1.f);
                return t * t * (3.f - 2.f * t);
            };
            const float left = ease(36, 84), right = ease(84, 155), lock = ease(155, 213);
            const float scan = -DX_PI_F * .5f - .32f * left + .64f * right;
            yaw = scan + (yaw - scan) * lock;
            const float horizon = .19f - .17f * left;
            pitch = horizon + (pitch - horizon) * lock;
        }
        camera->SetRotation(Quaternion::FromRotationY(yaw) * Quaternion::FromRotationX(pitch));
        if (shot < 2)
        {
            hero->UpdateFocusTarget();
            if (f % 3 == 0)
                std::ofstream("../ResourceEdit/LessonFrames/events.txt", std::ios::app)
                    << frame << " selected " << (hero->target == subject) << std::endl;
        }
    }
    if (clip == 2 && f == 93) hero->UpdateBend();
    if (f == action || (clip == 2 && f == 174))
    {
        const bool fly = clip == 2 && f == 174;
        hero->EndMomentumAim();
        hero->EndBend();
        if (fly) hero->GetPhysicsBody()->SetVelocity(Vector3::Zonly(10.5f));
        const bool ok = hero->TransferMomentum(fly);
        hero->SetMomentumTarget(nullptr);
        std::ofstream("../ResourceEdit/LessonFrames/events.txt", std::ios::app)
            << frame << " transfer " << ok << std::endl;
    }
    if (clip == 0 && f >= action + 41 && f < action + 134) hero->GetPhysicsBody()->SetVelocity(Vector3::Xonly(-9));
    if (clip >= 2)
    {
        const int jump = 174;
        if (f >= jump && f < jump + 80)
        {
            auto v = hero->GetPhysicsBody()->GetVelocity();
            v.z = 10.5f;
            hero->GetPhysicsBody()->SetVelocity(v);
        }
    }
    const auto pos = hero->GetTrans().pos;
    if (f % 15 == 0)
        std::ofstream("../ResourceEdit/LessonFrames/events.txt", std::ios::app)
            << frame << " pos " << pos.x << " " << pos.y << " " << pos.z << std::endl;
}

void GameScene::SaveLessonFrame()
{
    const auto& r = recording;
    if (r.frame < 0 || r.frame >= 1200) return;
    ActorSerch<Player>(actors)->DrawBendGuide(App::SCREEN_SIZE_X, App::SCREEN_SIZE_Y);
    GetDrawScreenGraph(0, 0, App::SCREEN_SIZE_X, App::SCREEN_SIZE_Y, r.full, FALSE);
    SetDrawScreen(r.scaled);
    SetDrawMode(DX_DRAWMODE_BILINEAR);
    DrawExtendGraph(0, 0, 896, 504, r.full, FALSE);
    char file[128];
    std::snprintf(file, sizeof(file), "../ResourceEdit/LessonFrames/%04d.jpg", r.frame);
    SaveDrawScreenToJPEG(0, 0, 896, 504, file, 80);
    SetDrawScreen(DX_SCREEN_BACK);
}

void GameScene::SubPreDraw(void)
{
    if (daylight && daylightBuffer >= 0) { DrawDaylight(); DrawWheelFault(); return; }
    if (harbour) harbour->Draw();
    if (!canalPerf || rideFrame >= 0) {
        map->Draw();
        return;
    }
    if (!route.empty()) {
        const auto& target = route[routeFrame < 0 ? 0 : routeFrame];
        camera->SetPos(target + Vector3(-600, 400, 0));
        camera->SetRotation(Quaternion::FromRotationY(DX_PI_F * 0.5f) * Quaternion::FromRotationX(0.45f));
        camera->SetFov(DX_PI_F / 3);
        camera->Apply();
    }
    if (!previousDraw) {
        std::string name = "CanalPerf";
        if (!route.empty()) name += ".Benchmark";
        if (renderScale != 1 || !route.empty()) name += "." + std::to_string(renderScale) + "x";
#ifdef _DEBUG
        name += ".Debug";

#endif
        samples.open(name + ".csv");
        samples << "frameMs,mapCpuMs,chunksMs,matchingMs,solverMs,candidates,uniquePairs,hits,x,y,z\n";
    }
    const auto start = GetNowHiPerformanceCount();
    map->Draw();
    const double drawMs = (GetNowHiPerformanceCount() - start) / 1000.0;
    if (previousDraw && samples && (route.empty() || routeFrame >= 0)) {
        const auto& c = GetCollisionManager()->GetCheckStats();
        const auto& p = ActorSerch<Player>(actors)->GetTrans().pos;
        samples << (start - previousDraw) / 1000.0 << ',' << drawMs << ',' << c.buildChunksMs
                << ',' << c.matchingMs << ',' << c.solverMs << ',' << c.pairCandidates
                << ',' << c.uniquePairs << ',' << c.hitPairs << ',' << p.x << ',' << p.y << ',' << p.z << '\n';
    }
    previousDraw = start;
    if (!route.empty() && ++routeFrame == static_cast<int>(route.size())) {
        samples.close();
        App::GetIns().GameEnd();
    }
}

namespace {
    // 完了カードを閉じて少し静かになった後、港の音を二度鳴らす（60fps換算）。
    constexpr float cardEnd = 245.f;
    constexpr float firstKnock = cardEnd + 45.f;
    constexpr float secondKnock = firstKnock + 60.f;
    constexpr float epilogueEnd = secondKnock + 180.f;
}

void GameScene::UpdateWheelJob(Player* player)
{
    using Job = CityMap::WheelJob;
    const float dt = TimeScale::Get();
    sparks = (std::max)(0.f,sparks-dt);
    clearedFlash = (std::max)(0.f,clearedFlash-dt);
    if (!player || relayGate >= 0 || map->WheelStatus() == Job::Waiting) return;
    const auto& p = player->GetTrans().pos;
    auto play = [](int id, float gain) {
        if (id < 0) return;
        auto& sound = SoundManager::GetIns();
        ChangeVolumeSoundMem(static_cast<int>(sound.MasterVolume()*sound.SeVolume()*gain),id);
        PlaySoundMem(id,DX_PLAYTYPE_BACK,TRUE);
    };
    if (map->WheelStatus() == Job::Done) {
        if (!completionShown) {
            completionShown = true;
            completion = 0;
            play(wheelLock,.9f);
        } else if (!logOpen && !camera->IsEvent() && completion < epilogueEnd) {
            const float previous = completion;
            completion = (std::min)(epilogueEnd,completion+dt);
            if (previous < firstKnock && completion >= firstKnock) play(wheelClank,.38f);
            if (previous < secondKnock && completion >= secondKnock) play(wheelClank,.30f);
        }
        return;
    }
    if (map->WheelStopped()) {
        sparks = 0;
        if (wheelClank >= 0 && CheckSoundMem(wheelClank) == 1) StopSoundMem(wheelClank);
        if (map->WheelStatus() == Job::Fault && map->OnInspectionDeck(p) &&
            !camera->IsEvent() && Input::GetIns().GetInfo(KEY_TYPE::WorkshopLog).down) {
            map->InspectWheel(p);
            clearedFlash = 28;
            play(wheelClear,.8f);
        }
        return;
    }
    if (map->WheelStatus() != Job::Fault) return;
    const float distance = map->WheelDistance(p);
    if (distance < 0 || distance > 21.f) { wheelTick = -1; return; }
    // 回転角から発生時刻を求め、停止・逆回転・スローと同期させる。
    const int tick = static_cast<int>(std::floor(map->WheelTurns()*12));
    if (tick == wheelTick) return;
    const bool heavy = tick%12 == 0 || wheelTick < 0;
    wheelTick = tick;
    sparks = 30;
    play(wheelClank,(heavy ? 1.f : .64f)*std::clamp((22.f-distance)/14.f,0.f,1.f));
}

void GameScene::DrawWheelFault()
{
    if (relayGate >= 0 || (map->WheelStatus() != CityMap::WheelJob::Fault && clearedFlash <= 0)) return;
    const auto p = map->WheelFaultPoint();
    if ((camera->GetPos()-p).LengthSq() > 4500.f*4500.f) return;
    int mode,alpha;
    GetDrawBlendMode(&mode,&alpha);
    SetUseLighting(FALSE);
    SetDrawBlendMode(DX_BLENDMODE_NOBLEND,255);
    auto bar = [](Vector3 a,Vector3 b,float radius,unsigned color) {
        DrawCapsule3D(a.ToVECTOR(),b.ToVECTOR(),radius,6,color,color,TRUE);
    };
    if (map->WheelStatus() == CityMap::WheelJob::Fault) {
        // 軸受けに引っ掛かった、発光する青い金属片。
        const Vector3 tip = p+Vector3(33,53,30);
        bar(p-Vector3(15,25,23),tip,13,GetColor(15,49,82));
        bar(p+Vector3(4,0,10),tip+Vector3(4,0,10),6,GetColor(51,235,255));
        bar(tip-Vector3(19,-9,0),tip+Vector3(19,-9,0),7,GetColor(249,186,58));
    }
    const bool cleared = clearedFlash > 0;
    const float t = 1.f-(cleared ? clearedFlash/28.f : sparks/30.f);
    if (t < 1.f) {
        SetDrawBlendMode(DX_BLENDMODE_ADD,static_cast<int>(255*(1-t*t)));
        for (int i=0;i<27;++i) {
            const float a = i*2.4f + wheelTick*.31f;
            const Vector3 v(std::cos(a)*(64+i%7*17),50.f+i%9*21,65+std::sin(a)*90);
            auto at = [&](float s){return p+v*s-Vector3::Yonly(238*s*s);};
            bar(at((std::max)(0.f,t-.105f)),at(t),2.7f,cleared ? GetColor(70,235,255) :
                GetColor(255,110+(i%4)*44,32));
        }
    }
    SetDrawBlendMode(mode,alpha);
    SetUseLighting(TRUE);
}

namespace {
    void DrawBasics(float moveProgress, float lookProgress)
    {
        using namespace WorkshopHud;
        const bool pad=Input::GetIns().LastInputKinds();
        const int cx=App::SCREEN_SIZE_X/2, y=App::SCREEN_SIZE_Y-82;
        const float phase=float(GetTickCount64()%1800)*DX_PI_F/900.f;
        const float glow=.5f+.5f*std::cos(phase);
        const auto pulse=GetColor(198+int(57*glow),132+int(91*glow),44+int(61*glow));
        face(cx-271,y-56,542,112,24);
        DrawLine(cx,y-32,cx,y+32,0x426467);
        for (int i=0;i<2;++i) {
            const float progress=i ? lookProgress : moveProgress;
            const bool done=progress>=1.f;
            const auto active=done ? mint : pulse;
            const int x=cx-202+i*264;
            const int dx=done ? 0 : int(6*std::sin(phase));
            if (pad) {
                // 左右のスティックを実機と同じ位置に描き、使う側だけを動かす。
                for (int side : {-1,1}) {
                    rect(x+side*26-11,y-24,22,12,5,muted);
                    DrawLineAA(float(x+side*26),float(y),float(x+side*34),float(y+20),paper,24);
                    disc(x+side*34,y+20,12,paper);
                }
                rect(x-42,y-19,84,38,17,paper);
                rect(x-16,y+9,12,4,2,teal);
                rect(x-12,y+5,4,12,2,teal);
                for(int side : {-1,1}) {
                    disc(x+25+side*6,y-6,2,teal);
                    disc(x+25,y-6+side*6,2,teal);
                }
                const int sx=x+(i ? 11 : -25), sy=y+(i ? 10 : -5);
                disc(x+(i ? -25 : 11),y+(i ? -5 : 10),8,ink);
                disc(x+(i ? -25 : 11),y+(i ? -5 : 10),5,muted);
                disc(sx,sy,14,ink);
                disc(sx+dx,sy,12,deep);
                disc(sx+dx,sy,10,active);
                center(sx+dx,sy-9,i ? "R" : "L",deep,FontKinds::HudSmall);
            } else if (!i) {
                auto key=[&](int kx,int ky,const char* letter){
                    rect(kx-14,ky-13,28,30,6,brass);
                    rect(kx-14,ky-14,28,27,6,active);
                    center(kx,ky-11,letter,ink);
                };
                key(x,y-17,"W"); key(x-32,y+16,"A");
                key(x,y+16,"S"); key(x+32,y+16,"D");
            } else {
                const int mx=x+dx;
                rect(mx-19,y-30,38,60,18,active);
                rect(mx-16,y-27,32,54,15,teal);
                DrawLine(mx-16,y-3,mx+16,y-3,active,2);
                DrawLine(mx,y-28,mx,y-3,active,2);
                rect(mx-4,y-21,8,15,4,ink);
                rect(mx-2,y-19,4,11,2,paper);
                for (int side : {-1,1}) {
                    const int tip=x+side*49;
                    DrawLine(x+side*29,y,tip,y,active,3);
                    DrawTriangle(tip,y,tip-side*9,y-7,tip-side*9,y+7,active,TRUE);
                }
            }
            label(x+60,y-27,pad ? (i ? "右スティック" : "左スティック") :
                (i ? "マウス" : "W A S D"),done ? mint : gold,FontKinds::HudBody);
            label(x+59,y-1,i ? "視点操作" : "移動",paper,FontKinds::HudTitle);
            rect(x+60,y+31,124,10,5,ink);
            const int fill=done ? 120 : int(120*progress);
            if (fill>0) rect(x+62,y+33,fill,6,fill<6 ? 0 : 3,done ? mint : gold);
            if (done) {
                const int tx=x+174;
                disc(tx,y+10,11,mint);
                DrawLine(tx-6,y+10,tx-2,y+14,ink,3);
                DrawLine(tx-2,y+14,tx+6,y+6,ink,3);
            }
        }
    }

    enum class MomentumCue { None, Take, Give, Boost };

    // 上段は勢いの流れ。入力側は従来のボタン図を使い、実際に操作すると閉じる。
    void DrawLesson(MomentumCue cue, bool lift, unsigned long long start)
    {
        using namespace WorkshopHud;
        const auto age=GetTickCount64()-start;
        const float t=float(age%2100)/2100.f;
        const int x=App::SCREEN_SIZE_X/2;
        const int y=App::SCREEN_SIZE_Y-211+int(10.f*(1.f-(std::min)(1.f,age/220.f)));
        const bool take=cue==MomentumCue::Take, boost=cue==MomentumCue::Boost;
        face(x-204,y-79,408,178,24);
        rect(x-190,y-65,380,104,15,0x164951);
        const int left=x-129,right=x+129;
        auto wheel=[&](int u,int v) {
            disc(u,v,39,deep);disc(u,v,36,gold);disc(u,v,31,teal);
            for(int i=0;i<4;++i){
                const float a=i*DX_PI_F*.5f+2*DX_PI_F*t;
                DrawLineAA(float(u),float(v),u+30*std::cos(a),v+30*std::sin(a),paper,9);
            }
            disc(u,v,11,ink);disc(u,v,6,gold);
        };
        auto mechanic=[&](int u,int v){
            rect(u-17,v+7,34,25,9,gold);
            rect(u-12,v+13,24,19,6,ink);
            for(int side : {-1,1}) {
                DrawLine(u+side*15,v+13,u+side*24,v+23,paper,7);
                disc(u+side*24,v+23,5,deep);
            }
            disc(u,v-9,21,deep);disc(u,v-8,18,paper);
            disc(u,v-16,20,gold);
            rect(u-24,v-18,48,7,3,brass);
            for(int side : {-1,1}) {
                disc(u+side*9,v-8,10,ink);disc(u+side*9,v-8,6,mint);
            }
            disc(u,v+22,6,mint);
        };
        if (take && lift) {
            for(int s : {-1,1})rect(left+s*27-3,y-51,6,77,3,muted);
            const int h=y+15-int(46*t);
            rect(left-36,h,72,12,4,gold);
            DrawTriangle(left-10,h-12,left,h-25,left+10,h-12,mint,TRUE);
        } else if (take) wheel(left,y-13);
        else if (boost) {
            disc(left,y-13,35,deep);
            disc(left,y-13,31,teal);
            const int h=y-13-int(4*std::sin(t*2*DX_PI_F));
            DrawTriangle(left-18,h,left,h-22,left+18,h,gold,TRUE);
            rect(left-7,h-2,14,22,3,gold);
        } else mechanic(left,y-13);
        if (take) mechanic(right,y-13);
        else if (boost) {
            const int h=y+5-int(31*std::sin(t*DX_PI_F));
            mechanic(right,h);
            for(int i : {-1,0,1})DrawLine(right+i*12,h+34,right+i*12,h+46,mint,3);
            DrawTriangle(right+28,y-13,right+38,y-29,right+48,y-13,gold,TRUE);
            DrawLine(right+38,y-13,right+38,y+8,gold,5);
        } else {
            rect(right-32,y-44,64,68,10,deep);
            rect(right-28,y-40,56,60,8,teal);
            rect(right-20,y-34,40,8,4,t>.65f ? mint : paper);
            gear(right,y-5,gold,teal);
        }
        for(int i=-2;i<=2;++i){
            const int u=x+i*30;
            const auto color=std::abs(t*6-3-i)<.9f ? gold : mint;
            DrawLine(u-5,y-24,u+5,y-13,color,5); DrawLine(u+5,y-13,u-5,y-2,color,5);
        }
        center(x,y+54,take ? (lift ? "上昇中に奪うと、上向きの勢いだ！" : "動くものを止めて、勢いをもらおう") :
            boost ? "足場に向かって走りながら使おう" : "止まった装置に勢いを送って動かそう",paper);
    }

    void DrawMomentumCue(MomentumCue cue)
    {
        using namespace WorkshopHud;
        if (cue==MomentumCue::None) return;
        const bool pad=Input::GetIns().LastInputKinds();
        const bool boost=cue==MomentumCue::Boost;
        const int cx=App::SCREEN_SIZE_X/2, y=App::SCREEN_SIZE_Y-78;
        const int x=cx-91;
        // スロー中も実時間で1.8秒周期。対象ボタンの色だけを変える。
        const float phase=float(GetTickCount64()%1800)*DX_PI_F/900.f;
        const float light=.5f+.5f*std::cos(phase);
        const auto pulse=GetColor(181+int(74*light),107+int(115*light),32+int(67*light));
        face(cx-153,y-47,306,94,24);
        DrawLine(cx-31,y-29,cx-31,y+29,0x426467);
        if (pad) {
            // 正面から見た左右のトリガーとグリップ。
            for (int side : {-1,1}) {
                const int tx=x+side*26;
                const bool active=side==(boost ? -1 : 1);
                rect(tx-15,y-36,30,22,7,active ? pulse : 0x527173);
                if (active) center(tx,y-34,boost ? "LT" : "RT",deep,FontKinds::HudSmall);
                DrawLineAA(float(tx),float(y+1),float(x+side*34),float(y+22),paper,24);
                disc(x+side*34,y+22,12,paper);
            }
            rect(x-41,y-15,82,34,16,paper);
            rect(x-31,y-1,16,5,2,ink);
            rect(x-26,y-6,6,15,2,ink);
            for(int i : {-1,1}) {
                disc(x+24+i*7,y+1,3,teal);
                disc(x+24,y+1+i*7,3,teal);
                disc(x+i*10,y+11,6,ink);
                disc(x+i*10,y+11,3,teal);
            }
        } else {
            rect(x-23,y-33,46,67,22,paper);
            rect(x-20,y-30,40,61,19,teal);
            for(int side : {-1,1}) {
                const int bx=x+(side<0 ? -20 : 2);
                const auto color=side==(boost ? 1 : -1) ? pulse : muted;
                rect(bx,y-29,18,27,9,color);
                DrawBox(bx,y-19,bx+18,y-2,color,TRUE);
            }
            rect(x-5,y-23,10,20,5,ink);
            rect(x-2,y-20,4,13,2,paper);
            DrawLine(x-20,y,x+20,y,ink,3);
        }
        label(cx-9,y-28,pad ? (boost ? "LT トリガー" : "RT トリガー") :
            (boost ? "右クリック" : "左クリック"),gold);
        label(cx-10,y-2,boost ? "自分に使う" : cue==MomentumCue::Take ?
            "勢いを奪う" : "勢いを渡す",paper,FontKinds::HudTitle);
    }

    void DrawWorkshopButton(int x, int y)
    {
        using namespace WorkshopHud;
        const bool pad = Input::GetIns().LastInputKinds();
        if (pad) disc(x,y,18,gold);
        else rect(x-18,y-17,36,34,7,gold);
        center(x,y-11,pad ? "Y" : "F",ink);
    }
}

void GameScene::DrawWorkshopLog()
{
    using namespace WorkshopHud;
    using Job = CityMap::WheelJob;
    const auto job=map->WheelStatus();
    const bool offer=job==Job::Waiting;
    const int cx=App::SCREEN_SIZE_X/2;
    if (!logOpen) {
        const int y=App::SCREEN_SIZE_Y-92;
        face(cx-131,y,262,54,24);
        DrawWorkshopButton(cx-82,y+27);
        center(cx+36,y+16,offer ? "作業台を調べる" : "整備手帳を開く",paper);
        return;
    }
    const int x=App::SCREEN_SIZE_X-503,y=144;
    face(x,y,468,353,22);
    disc(x+44,y+43,27,teal);
    gear(x+44,y+43,gold,teal);
    label(x+86,y+16,offer ? "新着依頼   /   01" : "整備手帳   /   01",gold,FontKinds::HudSmall);
    label(x+85,y+39,"大水車の異音",paper,FontKinds::HudTitle);
    rect(x+10,y+82,448,207,12,paper);
    if (offer) {
        label(x+32,y+101,"水門番からの伝言",teal);
        label(x+32,y+139,"「今朝から大水車が一周するたびに、",ink);
        label(x+32,y+168,"　カタン、と鳴るんだ。",ink);
        label(x+32,y+197,"　止まる前に見に来てくれないか？」",ink);
        DrawLine(x+32,y+235,x+436,y+235,0xdec89e);
        label(x+32,y+248,"行き先　 運河を下った先の大水車",teal);
    } else {
        label(x+32,y+102,job==Job::Done ? "点検完了　 青い金属片を回収" :
            job==Job::Cleared ? "点検中　 大水車を再始動しよう" : "受注中　 大水車を点検しよう",teal);
        const auto& log=ActorSerch<Player>(actors)->GetWorkLog();
        auto row=[&](int top,const char* action,unsigned count){
            DrawLine(x+32,top-10,x+436,top-10,0xdec89e);
            label(x+32,top,action,ink);
            DrawFormatStringToHandle(x+327,top,teal,font(FontKinds::HudBody),"%4u 回",count);
        };
        row(y+149,"勢いを奪った",log.taken);
        row(y+196,"機械に渡した",log.given);
        row(y+243,"自分に使った",log.boosted);
    }
    DrawWorkshopButton(x+60,y+320);
    label(x+114,y+309,offer ? "仕事を受ける" : "手帳を閉じる",paper);
    label(x+302,y+312,"離れると閉じる",muted,FontKinds::HudSmall);
}

void GameScene::CheckCommuteLesson(Player* player)
{
    using Page = CommuteLessonScene::Page;
    using Step = CityMap::Commute;
    if ((approach != Approach::Walk && approach != Approach::Arrived) || logOpen || commuteTip == 3) return;
    const auto p = player->GetTrans().pos;
    Vector3 target;
    const auto step = map->GuideCommute(p, target);
    const auto now = GetTickCount64();

    // 成功後の補足は操作を止めずに一度だけ話す。橋は下りきってから案内する。
    int tip = 0;
    if (step == Step::Carry || step == Step::Give) tip = 1;
    if (step == Step::Cross || step == Step::Lift) tip = 2;
    if (step == Step::Done) tip = 3;
    if (tip > commuteTip)
    {
        commuteTip = tip;
        tipUntil = now + (tip == 3 ? 5200 : 4000);
    }

    // 荷揚げ機では奪う目的だけを伝え、上向きの勢いを保持してから自己付与を教える。
    const float metres = (target - p).Length() / 150.f;
    const bool holding = player->HoldingMomentum();
    if (step == Step::Lift && !holding && metres < 9.f)
    {
        if (!liftIntroduced)
        {
            liftIntroduced = true;
            pendingLesson = 0;
            tipUntil = 0;
            commuteGoal = "あの高い踊り場まで飛びたいね。荷揚げ機から上向きの勢いをもらおう！";
            goalUntil = now + 4200;
        }
        return;
    }

    Page page;
    if (step == Step::Take && metres < 6.5f && !holding)
        page = Page::Take;
    else if (step == Step::Give && metres < 3.9f)
        page = Page::Give;
    else if (step == Step::Launch && holding)
        page = Page::Boost;
    else
    {
        pendingLesson = 0;
        commuteGoal = nullptr;
        return;
    }

    const unsigned bit = 1u << unsigned(page);
    if ((commutePages & bit) || tipUntil > now + 1500 || !player->GroundActor()) return;
    if (pendingLesson != bit)
    {
        pendingLesson = bit;
        tipUntil = 0;
        commuteGoal = CommuteLessonScene::Goal(page);
        goalUntil = now + 2500;
        return;
    }
    // 移動や視点操作は継続し、長押しやジャンプを中断しない。
    auto& input = Input::GetIns();
    if (now < goalUntil || input.GetInfo(KEY_TYPE::PlayerMomentumSteal).now ||
        input.GetInfo(KEY_TYPE::PlayerMomentumUse).now || input.GetInfo(KEY_TYPE::PlayerJump).now)
        return;
    commutePages |= bit;
    pendingLesson = 0;
    commuteGoal = nullptr;
    SceneManager::GetIns().PushScene(std::make_unique<CommuteLessonScene>(page));
}

void GameScene::DrawCommuteTip() const
{
    const auto now = GetTickCount64();
    if (commuteGoal && now < goalUntil)
    {
        CommuteLessonScene::DrawKomaLine(commuteGoal);
        return;
    }
    if (now >= tipUntil) return;
    const bool pad = Input::GetIns().LastInputKinds();
    const char* msg = nullptr;
    switch (commuteTip)
    {
    case 1:
        msg = pad ? "止まったね！　近くなら、RTをポンと押すだけでも奪えるよ。"
                  : "止まったね！　近くなら、左クリック一回でも奪えるよ。";
        break;
    case 2:
        msg = pad ? "橋が下りた！　渡すときも、相手を見てRTをポンと押せばいいよ。"
                  : "橋が下りた！　渡すときも、相手を見て左クリック一回でいいよ。";
        break;
    case 3:
        msg = pad ? "LTをポンと押しても飛べるよ。手ぶらなら、狙った荷台から奪ってすぐ使えるんだ！"
                  : "右クリック一回でも飛べるよ。手ぶらなら、狙った荷台から奪ってすぐ使えるんだ！";
        break;
    }
    if (msg) CommuteLessonScene::DrawKomaLine(msg, commuteTip == 2 ? 100 : 0);
}

void GameScene::UpdateApproach(Player* player)
{
    auto& input=Input::GetIns();
    const auto p=player->GetTrans().pos;
    const auto velocity=player->GetPhysicsBody()->GetVelocity();
    if (approach==Approach::Basics) {
        const auto now=GetTickCount64();
        const unsigned dt=lastBasicsTick && now-lastBasicsTick<=100 ? unsigned(now-lastBasicsTick) : 0;
        lastBasicsTick=now;
        const bool moving=input.GetLeftStickVec(false).Length()>.2f ||
            input.GetInfo(KEY_TYPE::PlayerMoveRight).now!=input.GetInfo(KEY_TYPE::PlayerMoveLeft).now ||
            input.GetInfo(KEY_TYPE::PlayerMoveFront).now!=input.GetInfo(KEY_TYPE::PlayerMoveBack).now;
        const bool looking=input.GetMouseMoveVec().Length()>0.f || input.GetRightStickVec(false).Length()>.2f;
        if (moving && moveMs<moveGoalMs) moveMs+=dt;
        if (looking && lookMs<lookGoalMs) lookMs+=dt;
    }
    jumped |= velocity.y>12.f;
    if (input.GetInfo(KEY_TYPE::PlayerDash).now && std::hypot(velocity.x,velocity.z)>10.5f)
        dashed |= ++dashFrames>=8;

    // 橋を迂回しても、到着後に古い操作案内を残さない。
    const float beforeCargo=(p.x-map->BridgeCargo().x)/150.f;
    if (map->HasCommute())
    {
        Vector3 recovery;
        if (map->UpdateCommute(p, player->GroundActor() && velocity.y <= .01f, recovery))
        {
            player->ResetRelay(recovery, -DX_PI_F * .5f, false);
            static_cast<FollowRemoteCamera*>(camera)->SnapBehind(-DX_PI_F * .5f);
            return;
        }
        if (map->WorkshopOpen())
            approach = Approach::Arrived;
        else if (beforeCargo < -.6f || player->HoldingMomentum())
            approach = Approach::Walk;
        else if (approach == Approach::Basics &&
                 ((moveMs >= moveGoalMs && lookMs >= lookGoalMs) || beforeCargo < 2.8f))
            approach = Approach::Jump;
        return;
    }
    if ((p-map->WorkshopEntry()).LengthSq()<2.5f*2.5f*150*150 || player->HoldingMomentum() || map->WorkshopOpen()) {
        approach=Approach::Arrived;
        return;
    }
    if (approach==Approach::Basics && moveMs>=moveGoalMs && lookMs>=lookGoalMs && ++basicsDoneFrames>=25)
        approach=Approach::Jump;
    if (approach==Approach::Jump && beforeCargo<-.6f) approach=Approach::Dash;
    if (approach==Approach::Dash && (dashed || p.x<map->WorkshopEntry().x+3.6f*150)) approach=Approach::Walk;
}

void GameScene::DrawApproach(Player* player)
{
    using namespace WorkshopHud;
    const auto p=player->GetTrans().pos;
    const auto entry=map->WorkshopEntry();
    const bool jump=approach==Approach::Jump;
    bool dash=approach==Approach::Dash;
    const bool pad=Input::GetIns().LastInputKinds();
    const bool onBridge=p.x>entry.x+3.6f*150;
    const char* goal=jump ? "荷箱を跳び越えよう" : dash ? "橋の先まで走ろう" :
        onBridge ? "橋を渡って工房へ" : "歯車の看板が工房の目印";
    Vector3 routeTarget;
    const bool routeGuide = map->HasCommute() && approach == Approach::Walk;
    if (routeGuide)
    {
        using Step = CityMap::Commute;
        const auto step = map->GuideCommute(p, routeTarget);
        MomentumCue cue = MomentumCue::None;
        switch (step)
        {
        case Step::Take:
            goal = "動く荷台から勢いを奪おう";
            cue = MomentumCue::Take;
            break;
        case Step::Carry:
            goal = "止めた荷台を渡ろう";
            break;
        case Step::Give:
            goal = "台車に勢いを渡そう";
            cue = MomentumCue::Give;
            break;
        case Step::Opening:
            goal = "跳ね橋が下りるよ！";
            break;
        case Step::Cross:
            dash = !dashed;
            goal = dash ? "走って橋を渡ろう" : "橋を渡って右の荷揚げ機へ";
            break;
        case Step::Lift:
            goal = "上昇中の荷台を狙おう";
            cue = MomentumCue::Take;
            break;
        case Step::Launch:
            goal = "前進しながら自分に使おう";
            cue = MomentumCue::Boost;
            break;
        case Step::Land:
            goal = "緑の踊り場に着地しよう";
            break;
        case Step::Done:
            goal = "坂を下って工房の作業台へ";
            break;
        }
        if (player->HoldingMomentum() && (step == Step::Lift || step == Step::Take))
        {
            goal = "今の勢いを自分に使おう";
            cue = MomentumCue::Boost;
        }
        if (cue != MomentumCue::None)
        {
            const bool self = cue == MomentumCue::Boost;
            const char* button =
                pad ? (self ? "LT 長押し" : "RT 長押し") : (self ? "右クリック長押し" : "左クリック長押し");
            face(26, 153, 308, 98, 18);
            label(46, 170, button, gold, FontKinds::HudTitle);
            label(46, 209,
                  self                       ? "向きを調整して離す"
                  : cue == MomentumCue::Give ? "台車を狙って離す"
                  : step == Step::Lift       ? "上がる荷台を狙って離す"
                                             : "動く荷台を狙って離す",
                  paper);
        }
    }
    face(26,24,308,120,20);
    disc(70,65,27,teal); gear(70,65,gold,teal);
    label(110,39,routeGuide ? "コマ   /   出勤" : "出勤   /   上流運河",gold,FontKinds::HudSmall);
    label(109,61,"工房へ向かおう",paper,FontKinds::HudTitle);
    rect(35,100,290,35,11,paper);
    label(48,107,goal,ink);
    if (!routeGuide) DrawFormatStringToHandle(265,109,teal,font(FontKinds::HudSmall),"%.0f m",(entry-p).Length()/150.f);

    // 橋の出口まで直進し、そこから工房前へ案内する。
    auto target=entry;
    if (onBridge) { target.z=map->BridgeCargo().z; target.x+=2.f*150; }
    if (routeGuide) target=routeTarget;
    if (jump) {
        target=map->BridgeCargo();
        target.y-=100.f;
    }
    target.y+=235.f+12.f*std::sin(float(GetTickCount64()%1600)*DX_PI_F/800.f);
    const auto local=camera->GetRotation().Inversed().Rotate(target-camera->GetPos());
    const int cx=App::SCREEN_SIZE_X/2;
    // UI用カメラの投影状態には依存せず、追従カメラの画角を使う。
    const float focal=App::SCREEN_SIZE_Y*.5f/std::tan(camera->GetFov()*.5f);
    const float sx=cx+local.x*focal/(std::max)(1.f,local.z);
    const float sy=App::SCREEN_SIZE_Y*.5f-local.y*focal/(std::max)(1.f,local.z);
    if (local.z>0 && sx>32 && sx<App::SCREEN_SIZE_X-32) {
        const int x=int(sx),y=int(std::clamp(sy,45.f,615.f));
        disc(x,y,20,deep);disc(x,y,17,gold);
        DrawTriangle(x-11,y+16,x+11,y+16,x,y+30,deep,TRUE);
        DrawTriangle(x-8,y+14,x+8,y+14,x,y+25,gold,TRUE);
        if (jump) {
            DrawLine(x-8,y+3,x,y-5,ink,4);DrawLine(x,y-5,x+8,y+3,ink,4);
        } else {
            DrawTriangle(x-11,y-1,x,y-11,x+11,y-1,ink,TRUE);
            DrawBox(x-7,y-2,x+7,y+8,ink,TRUE); DrawBox(x-2,y+2,x+2,y+8,gold,TRUE);
        }
    } else {
        const int side=local.x<0 ? -1 : 1,x=cx+side*(cx-48),y=App::SCREEN_SIZE_Y/2;
        disc(x,y,22,ink);DrawTriangle(x+side*12,y,x-side*7,y-11,x-side*7,y+11,gold,TRUE);
    }
    if (approach==Approach::Basics) DrawBasics(float(moveMs)/moveGoalMs,float(lookMs)/lookGoalMs);
    if (!jump && !dash) return;
    const int y=App::SCREEN_SIZE_Y-78,x=cx-114;
    const float t=float(GetTickCount64()%1700)/1700.f;
    const auto pulse=jump && jumped ? mint : GetColor(255,175+int(51*std::sin(t*DX_PI_F)),74);
    face(cx-181,y-45,362,90,22);
    if (pad) {
        disc(x,y,27,deep); disc(x,y,24,pulse);
        center(x,y-14,jump ? "A" : "X",ink,FontKinds::HudTitle);
    } else {
        rect(x-48,y-19,96,43,9,brass);rect(x-48,y-21,96,40,9,pulse);
        center(x,y-11,jump ? "Space" : "Shift",ink);
    }
    label(cx-43,y-27,jump ? "ジャンプ" : "ダッシュ",paper,FontKinds::HudTitle);
    label(cx-43,y+6,jump ? "荷箱の手前で押す" : "移動中に長押し",muted,FontKinds::HudSmall);
    const int ax=cx+119;
    if (jump) {
        rect(ax-10,y+4,20,20,3,brass);
        DrawLine(ax-8,y+6,ax+8,y+22,paper,2); DrawLine(ax+8,y+6,ax-8,y+22,paper,2);
        for(int j=0;j<9;++j) disc(ax-32+j*8,y+16-int(36*std::sin(j*DX_PI_F/8)),2,muted);
        disc(ax-32+int(t*64),y+16-int(36*std::sin(t*DX_PI_F)),6,gold);
    } else for(int i=-1;i<=1;++i) {
        const int u=ax+i*18+int(t*8);
        DrawLine(u-7,y-13,u+4,y,pulse,5);DrawLine(u+4,y,u-7,y+13,pulse,5);
    }
}

void GameScene::DrawJobHud(Player* player)
{
    using namespace WorkshopHud;
    using Job=CityMap::WheelJob;
    const auto job=map->WheelStatus();
    const auto& p=player->GetTrans().pos;
    const bool holding=player->HoldingMomentum();
    if (logOpen) return;
    if (job==Job::Done) {
        if (!completionShown || completion>=epilogueEnd) return;
        if (completion>=cardEnd) {
            if (completion<firstKnock) return;
            const int cx=App::SCREEN_SIZE_X/2;
            const float edge=(std::min)(completion-firstKnock,epilogueEnd-completion);
            const float offset=(std::max)(0.f,1.f-edge/12.f);
            const int top=36-int(110*offset*offset);
            face(cx-200,top,400,68,20);
            center(cx,top+9,completion<secondKnock ? "カン……" : "カン……　カン……",gold);
            center(cx,top+35,completion<secondKnock ? "遠くで金属が鳴った。" : "……港の方から聞こえる。",paper);
            return;
        }
        const float slide=(std::max)(0.f,1.f-(std::min)(cardEnd-completion,completion)/18.f);
        const int cx=App::SCREEN_SIZE_X/2,y=39-int(175*slide*slide);
        face(cx-226,y,452,130,23);
        rect(cx-85,y-10,170,34,16,gold);
        center(cx,y-4,"仕事完了",ink);
        center(cx,y+36,"大水車の異音",paper,FontKinds::HudTitle);
        center(cx,y+82,"異音が消えた！　青い金属片を回収した",mint);
        gear(cx-157,y+50,gold,ink);
        gear(cx+157,y+50,gold,ink);
        return;
    }
    const bool intro=job==Job::Waiting;
    const bool open=map->WorkshopOpen();
    const bool stopped=map->WheelStopped();
    const bool deck=map->OnInspectionDeck(p);
    const float distance=map->WheelDistance(p);
    MomentumCue cue=MomentumCue::None;
    const char* task=nullptr;
    char destination[96];
    int step=0;
    if (intro) {
        if (open) { task="工房の作業台を調べよう"; step=2; }
        else if (map->WorkshopHint(p,holding)) {
            task=holding ? "制御装置に勢いを渡そう" : "風車から勢いを奪おう";
            step=holding ? 1 : 0;
            cue=holding ? MomentumCue::Give : MomentumCue::Take;
        } else return;
    } else {
        if (deck) {
            if (!stopped) task=holding ? "保持中の勢いを手放そう" : "大水車の勢いを奪おう";
            else task=job==Job::Fault ? "青い金属片を取り除こう" : "大水車に勢いを戻そう";
            if (!stopped && !holding) cue=MomentumCue::Take;
            if (stopped && job==Job::Cleared && holding) cue=MomentumCue::Give;
        } else if (distance>=0 && distance<12) {
            if (!holding && std::abs(player->GetPhysicsBody()->GetVelocity().y)>2.f) {
                task="点検足場に着地しよう";
            } else {
                task=holding ? "前進しながら勢いを使って足場へ" : "上昇するリフトの勢いを奪おう";
                cue=holding ? MomentumCue::Boost : MomentumCue::Take;
            }
        } else {
            if (distance>=0) std::snprintf(destination,sizeof(destination),"運河沿いの大水車へ　 %.0f m",distance);
            else std::snprintf(destination,sizeof(destination),"運河沿いの大水車へ");
            task=destination;
        }
        step=job==Job::Cleared ? 3 : stopped ? 2 : deck ? 1 : 0;
    }
    const int x=26,y=24;
    const int cardWidth=intro ? 308 : 356;
    face(x,y,cardWidth,120,20);
    disc(x+44,y+41,27,teal);
    gear(x+44,y+41,gold,teal);
    label(x+84,y+15,intro ? "工房   /   始業準備" : "整備依頼   /   01",gold,FontKinds::HudSmall);
    label(x+83,y+37,intro ? "工房を開けよう" : "大水車の異音",paper,FontKinds::HudTitle);
    const int count=intro ? 3 : 4;
    for (int i=0;i<count;++i)
        rect(x+cardWidth-22-17*(count-i),y+21,13,6,3,i<step ? mint : i==step ? gold : 0x527173);
    rect(x+9,y+76,cardWidth-18,35,11,paper);
    DrawLineAA(x+24,y+87,x+31,y+93,brass,3);
    DrawLineAA(x+31,y+93,x+24,y+100,brass,3);
    label(x+44,y+83,task,ink);
    const bool lift=!intro && !deck && distance>=0 && distance<12;
    const int nextLesson=intro && !open ? (holding ? 2 : 1) :
        lift && !liftExplained ? (holding ? 4 : 3) : 0;
    if (lesson==4 && !holding && player->GetWorkLog().boosted>boostAtLesson) liftExplained=true;
    if (lesson!=nextLesson) {
        if (nextLesson==4) boostAtLesson=player->GetWorkLog().boosted;
        lesson=nextLesson;
        lessonStart=GetTickCount64();
    }
    if (lesson && !(lift && liftExplained) && cue!=MomentumCue::None) DrawLesson(cue,lift,lessonStart);
    DrawMomentumCue(cue);
    if (deck && stopped && job==Job::Fault) {
        const int cx=App::SCREEN_SIZE_X/2,top=App::SCREEN_SIZE_Y-92;
        face(cx-130,top,260,54,24);
        DrawWorkshopButton(cx-81,top+27);
        center(cx+37,top+16,"異物を取り除く",paper);
    }
}

void GameScene::SubUiDraw(void)
{
    WorkshopHud::Paint paint;
    auto* player=ActorSerch<Player>(actors);
    if (!player) return;
    if (recording.full>=0) { SaveLessonFrame(); return; }
    if (SceneManager::GetIns().GetScene()!=this) return;
    if (wake.active) { DrawWake(); return; }
    if (greeting.active) { DrawGreeting(); return; }
    if (daylight && !Player::isFirstCameraEvent && !camera->IsEvent()) {
        if (approach!=Approach::Arrived) DrawApproach(player);
        else DrawJobHud(player);
        if (nearBench) DrawWorkshopLog();
        if (!logOpen && approach!=Approach::Dash) DrawCommuteTip();
    }
    player->DrawBendGuide(App::SCREEN_SIZE_X,App::SCREEN_SIZE_Y);
}

void GameScene::SubPreRelease(void)
{
    if (recording.full>=0) DeleteGraph(recording.full);
    if (recording.scaled>=0) DeleteGraph(recording.scaled);
    for (int sound : {wheelClank,wheelClear,wheelLock}) if (sound >= 0) DeleteSoundMem(sound);
    wheelClank = wheelClear = wheelLock = -1;
    auto freeGraph = [](int& h) { if (h >= 0) DeleteGraph(h); h = -1; };
    for (int& h : stoneMaps) freeGraph(h);
    for (int& h : glow) freeGraph(h);
    freeGraph(opaqueCopy);
    freeGraph(farDepth);
    farValid = bakedNormals = false;
    if (wake.sound>=0) DeleteSoundMem(wake.sound);
    if (faceBuffer >= 0) DeleteShaderConstantBuffer(faceBuffer);
    faceBuffer = -1;
    if (hdTrack >= 0) MV1DetachAnim(hdHero,hdTrack);
    if (hdHero >= 0) MV1DeleteModel(hdHero);
    if (hdMotion >= 0) MV1DeleteModel(hdMotion);
    hdTrack = hdHero = hdMotion = -1;
    greetingSpeaker = nullptr;
    residents.clear();
    if (komaTrack >= 0) MV1DetachAnim(komaModel,komaTrack);
    if (komaIdle >= 0) MV1DeleteModel(komaIdle);
    if (komaModel >= 0) MV1DeleteModel(komaModel);
    if (waveBuffer>=0) DeleteShaderConstantBuffer(waveBuffer);
    waveBuffer=-1;
    if (finishBuffer >= 0) DeleteShaderConstantBuffer(finishBuffer);
    finishBuffer = -1;
    if (cameraDepth >= 0) DeleteGraph(cameraDepth);
    if (ssaoBuffer >= 0) DeleteShaderConstantBuffer(ssaoBuffer);
    cameraDepth = ssaoBuffer = -1;
    if (sunDepth >= 0) DeleteGraph(sunDepth);
    if (daylightBuffer >= 0) DeleteShaderConstantBuffer(daylightBuffer);
    sunDepth = daylightBuffer = -1;
    if (harbour) harbour->Release();
	if (map != nullptr) {
		map->Release();
		delete map;
		map = nullptr;
	}
}

void GameScene::CreateCamera(void)
{
	auto* followCamera = new FollowRemoteCamera(&ActorSerch<Player>(actors)->GetTrans().pos);
	followCamera->SetStageCollision(GetCollisionManager());
	camera = followCamera;

	// カメラの当たり判定オペレーターを追加
	AddActor(new CameraPointCollOperator(camera->GetPos()));
	AddActor(new CameraLineCollOperator(camera->GetPos(), ActorSerch<Player>(actors)->GetTrans().pos));
}
