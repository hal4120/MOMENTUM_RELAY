#include "GameScene.h"

#include <stdexcept>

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

#include "../Common/PostEffect/UnderWaterPostEffect/UnderWaterPostEffect.h"

#include "../../Object/Maps/CityMap.h"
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
	ShaderResourceManager::GetIns().CreatePixelShader(PIXEL_SHADER_TYPE::Water);
	ShaderResourceManager::GetIns().CreatePixelShader(PIXEL_SHADER_TYPE::UnderWater);
	ShaderResourceManager::GetIns().CreatePixelShader(PIXEL_SHADER_TYPE::SkyBox);

	ShaderResourceManager::GetIns().CreateVertexShader(VERTEX_SHADER_TYPE::Default1Frame);
	ShaderResourceManager::GetIns().CreateVertexShader(VERTEX_SHADER_TYPE::RimLight1Frame);

	for (int i = 1; i < __argc; ++i) {
        if (std::strcmp(__argv[i], "--tutorial") == 0) canalPerf = false;
        else {
            for (int scale : {1, 2, 4, 8}) {
                const std::string flag = scale == 1 ? "--canal-perf" : "--canal-perf-" + std::to_string(scale) + "x";
                if (flag == __argv[i]) {
                    canalPerf = true;
                    renderScale = scale;
                }
            }
        }
    }
    if (canalPerf) playerStart = Vector3(-3435.29235f, 82.5f, -1887.20528f);
    const std::string root = canalPerf ? "Data/Maps/CanalCity_PerfTest" : "Data/Maps/TutorialStage01";
    const std::string variant = renderScale == 1 ? "Static" : "Render" + std::to_string(renderScale) + "x";
    const std::string path = root + (canalPerf ? "/CityMap.Perf" + variant + ".json" : "/CityMap.json");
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
	AddActor(new CityCollisionActor(*map));

	GoalArea* goal = new GoalArea();
	AddActor(goal);
	goal->SetPos(canalPerf ? Vector3(7321.6938f, 442.5f, -171.384935f) : Vector3(-864.0f, 817.5f, 12112.0f));

#pragma region テストオブジェクト

	const Quaternion pendulumYaw = Quaternion::FromRotationY(DX_PI_F * 0.5f);
	for (PendulumDefinition definition : map->GetPendulums()) {
		if (!canalPerf) definition.rotation = pendulumYaw * definition.rotation;
		AddActor(new Pendulum(definition));
	}

#pragma endregion

	AddActor(new Player(playerStart));
}

void GameScene::SubPreInit(void)
{
    if (!map->ValidateLoadedModels()) {
        throw std::runtime_error("Failed to finish loading map models.");
    }
}

void GameScene::SubPostInit(void)
{
    // SceneManagerにGameSceneが登録された後にイベントを開始する。
    // Load中のCreateCamera()から開始するとGetScene()が旧シーンを返す。
    const Vector3& goalPos = ActorSerch<GoalArea>(actors)->GetTrans().pos;

    if (!route.empty()) return;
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
    if (route.empty()) return;
    Player* player = ActorSerch<Player>(actors);
    player->SetPos(route[routeFrame < 0 ? 0 : routeFrame]);
    player->GetPhysicsBody()->SetVelocity(Vector3(0.0f));
}

void GameScene::SubPostUpdate(void)
{
    Player* player = ActorSerch<Player>(actors);
    if (player != nullptr && player->GetTrans().pos.y < -1000.0f) {
        player->SetPos(playerStart);
        player->GetPhysicsBody()->SetVelocity(Vector3(0.0f));
    }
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

	//switch (ActorSerch<Water>(actors)->UnderWaterPostEffectSwitch()) {
	//case -1: { break; }
	//case 0: { RemovePostEffect<UnderWaterPostEffect>(); break; }
	//case 1: { AddPostEffect(new UnderWaterPostEffect()); break; }
	//}
}

void GameScene::SubPreDraw(void)
{
	if (!canalPerf) {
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

void GameScene::SubUiDraw(void)
{
	DrawControlGuide();
	DrawMomentumGuide();
}

void GameScene::SubPreRelease(void)
{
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

void GameScene::DrawControlGuide(void)
{
	// 操作説明の開閉状態
	static bool isOpen = false;

	// 前フレームのキー入力状態
	static bool prevKeyDown = false;

	// キー「1」の現在の入力状態
	const bool keyDown = CheckHitKey(KEY_INPUT_1) != 0;

	// ダウントリガーで開閉を切り替える
	if (keyDown && !prevKeyDown) {
		isOpen = !isOpen;
	}

	// 次フレーム用に入力状態を保存
	prevKeyDown = keyDown;

	constexpr int BASE_X = 20;
	constexpr int BASE_Y = 20;

	constexpr int LABEL_X = BASE_X;
	constexpr int INPUT_X = BASE_X + 125;

	constexpr int ITEM_HEIGHT = 66;
	constexpr int LINE_HEIGHT = 23;

	const int font = Font::GetIns().GetFont(FontKinds::Default20);

	const unsigned int white = GetColor(255, 255, 255);
	const unsigned int yellow = GetColor(255, 225, 120);
	const unsigned int shadow = GetColor(35, 35, 35);

	// 文字に影をつけて描画
	auto drawText = [&](int x, int y, const char* str, unsigned int color)
		{
			DrawStringToHandle(x + 2, y + 2, str, shadow, font);
			DrawStringToHandle(x, y, str, color, font);
		};

	// 閉じている場合
	if (!isOpen) {
		drawText(BASE_X, BASE_Y, "キーボード「1」で操作説明を開く", yellow);
	}
	// 開いている場合
	else {

		drawText(BASE_X, BASE_Y, "キーボード「1」で操作説明を閉じる", yellow);

		// 操作項目の描画
		auto drawItem = [&](int index,
			const char* label,
			const char* keyboard,
			const char* controller)
			{
				const int y = BASE_Y + 40 + index * ITEM_HEIGHT;

				drawText(LABEL_X, y + 10, label, yellow);
				drawText(INPUT_X, y,
					keyboard, white);
				drawText(INPUT_X, y + LINE_HEIGHT,
					controller, white);
			};

		drawItem(0,
			"視点操作",
			"キーボード　　：マウス",
			"コントローラー：右スティック"
		);

		drawItem(1,
			"移動",
			"キーボード　　：WASDキー",
			"コントローラー：左スティック"
		);

		drawItem(2,
			"ダッシュ",
			"キーボード　　：左Shift",
			"コントローラー：X / Yボタン"
		);

		drawItem(3,
			"ジャンプ",
			"キーボード　　：スペースキー",
			"コントローラー：A / Bボタン"
		);

		drawItem(4,
			"回避",
			"キーボード　　：左Ctrl",
			"コントローラー：左トリガー"
		);
	}
}

void GameScene::DrawMomentumGuide(void)
{
	// 勢い操作説明の開閉状態
	static bool isOpen = false;

	// 前フレームの入力状態
	static bool prevKeyDown = false;

	// キー「2」のダウントリガー
	const bool keyDown = CheckHitKey(KEY_INPUT_2) != 0;

	if (keyDown && !prevKeyDown) {
		isOpen = !isOpen;
	}

	prevKeyDown = keyDown;

	// 右側の描画位置
	constexpr int BASE_X = 850;
	constexpr int BASE_Y = 20;

	const int font = Font::GetIns().GetFont(FontKinds::Default20);

	const unsigned int white = GetColor(255, 255, 255);
	const unsigned int yellow = GetColor(255, 225, 120);
	const unsigned int cyan = GetColor(120, 230, 255);
	const unsigned int shadow = GetColor(35, 35, 35);

	// 影付き文字描画
	auto drawText = [&](int x, int y, const char* str, unsigned int color)
		{
			DrawStringToHandle(x + 2, y + 2, str, shadow, font);
			DrawStringToHandle(x, y, str, color, font);
		};

	// 開閉案内
	if (!isOpen) {
		drawText(BASE_X, BASE_Y,
			"キーボード「2」で能力説明を開く", yellow);
		return;
	}

	drawText(BASE_X, BASE_Y, "キー「2」で操作説明を閉じる", yellow);

	drawText(BASE_X, BASE_Y + 40, "左クリック / RT", cyan);
	drawText(BASE_X, BASE_Y + 72, "短押しで対象から奪う。保持中は対象に渡す", white);
	drawText(BASE_X, BASE_Y + 104, "長押しでスロー照準。離すと実行", white);

	drawText(BASE_X, BASE_Y + 152, "右クリック / LT", cyan);
	drawText(BASE_X, BASE_Y + 184, "押すと保持した勢いを自分に使う", white);
	drawText(BASE_X, BASE_Y + 216, "未保持なら対象から奪ってそのまま使う", white);
	drawText(BASE_X, BASE_Y + 248, "スロー照準中も使用可能", white);
}
