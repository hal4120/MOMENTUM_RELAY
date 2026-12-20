#pragma once
#include <fstream>
#include "../../Common/Vector3.h"

#include"../SceneBase.h"

class CityMap;

class GameScene : public SceneBase
{
public:
	GameScene();
    static bool BenchmarkRequested();
    static bool RideTestRequested();
	~GameScene()override;

private:

	// スカイボックスを使用する
	bool UseSkyBox(void)const override { return true; }

#pragma region 主要関数再定義

	// 読み込み
	void SubPostLoad(void)override;

	// 初期化

	void SubPreInit(void) override;	void SubPostInit(void)override;

	// 更新
	void SubPostUpdate(void)override;

	// 描画
	void SubPreDraw(void) override;

	// UI描画
	void SubUiDraw(void)override;

	// 解放
	void SubPreRelease(void) override;

#pragma endregion

	void CreateCamera(void)override;

	void DrawControlGuide(void);

	void DrawMomentumGuide(void);

	CityMap* map;
    std::unique_ptr<CityMap> harbour;
    std::vector<ActorBase*> platforms;
    double harbourSeconds = 0;
    int rideFrame = -1;
    std::ofstream rideLog;
    bool canalPerf = true;
    int renderScale = 1;
    std::vector<Vector3> route;
    int routeFrame = -120; // Warm up at the first camera position.
    void SubPreUpdate() override;
    Vector3 playerStart = Vector3(-100, 83, 680);
    long long previousDraw = 0;
    std::ofstream samples;
};