#pragma once
#include <fstream>
#include "../../Common/Vector3.h"

#include"../SceneBase.h"
#include "../../Manager/Camera/CameraEvent/GreetingCameraEvent.h"

class CityMap;
class Player;

class GameScene : public SceneBase
{
public:
	GameScene();
    bool IsWakingKoma() const { return wake.active || greeting.active; }
    static bool LessonRecording();
    static bool HdOpeningRequested();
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

    void DrawJobHud(Player* player);
    void UpdateApproach(Player* player);
    void DrawApproach(Player* player);
    enum class Approach { Basics, Jump, Dash, Walk, Arrived };
    Approach approach = Approach::Arrived;
    bool jumped = false, dashed = false;
    unsigned moveMs = 0, lookMs = 0;
    unsigned long long lastBasicsTick = 0;
    static constexpr unsigned moveGoalMs = 1000, lookGoalMs = 600;
    int basicsDoneFrames = 0, dashFrames = 0;
    struct Recording {
        int frame=-1, full=-1, scaled=-1;
        class CanalActor *deck=nullptr, *cart=nullptr, *lift=nullptr;
    } recording;
    void StageLesson(Player* player);
    void SaveLessonFrame();
    unsigned commutePages = 0;
    unsigned pendingLesson = 0;
    const char* commuteGoal = nullptr;
    unsigned long long goalUntil = 0;
    bool liftIntroduced = false;
    int commuteTip = 0;
    unsigned long long tipUntil = 0;
    void DrawCommuteTip() const;
    void CheckCommuteLesson(Player* player);
    int lesson = 0;
    bool liftExplained = false;
    unsigned boostAtLesson = 0;
    unsigned long long lessonStart = 0;

	CityMap* map;
    std::unique_ptr<CityMap> harbour;
    std::vector<ActorBase*> platforms;
    double harbourSeconds = 0;
    int rideFrame = -1;
    std::ofstream rideLog;
    bool canalPerf = true;
    bool daylight = false;
    int cameraDepth = -1;
    int ssaoBuffer = -1;
    bool ssaoEnabled = true, ssaoKey = false;
    int sunDepth = -1, farDepth = -1;
    // The fixed sun and static buildings only need a new far map after travel.
    MATRIX cachedFarVP{};
    VECTOR cachedFarCenter{};
    bool farValid = false;
    int opaqueCopy = -1;
    int finishBuffer = -1;
    int glow[2] = {-1,-1};
    int stoneMaps[4] = {-1,-1,-1,-1};
    bool bakedNormals = false;
    KomaWakeShot wake;
    MorningGreeting greeting;
    void UpdateGreeting(Player* player);
    void DrawGreeting() const;
    int wakeEyes[2] = {-1,-1};
    void UpdateWake(Player* player);
    void PoseWake(Player* player);
    void DrawWake() const;
    float waveTime = 0, immersion = 0;
    struct Ripple { VECTOR origin; float age, power; };
    struct Spray { VECTOR pos, velocity; float radius, surface; };
    std::vector<Ripple> ripples;
    std::vector<Spray> spray;
    std::vector<VERTEX3D> sprayMesh;
    int waveBuffer=-1;
    unsigned spraySeed=17;
    int wrists[2]={-1,-1}, stroke=-1;
    float previousStroke=0, wakeDelay=0;
    void UpdateWaterEffects(Player* player);
    void DrawSpray();
    void UpdateKoma(const Vector3& center, const Vector3& forward);
    int faceBuffer = -1;
    int hdHero = -1, hdMotion = -1, hdTrack = -1;
    std::vector<class NpcBase*> residents;
    const NpcBase* greetingSpeaker = nullptr;
    int komaModel = -1, komaIdle = -1, komaTrack = -1, komaWheel = -1;
    float komaLength = 0, komaYaw = 0;
    VECTOR komaPos{};
    bool komaReady = false;
    bool farShadows = true, bloom = true, fxaa = true, normalMapping = true;
    bool waterEffects = true, grading = true;
    bool effectKeys[6]{};
    bool FinishWorld(int src, int dst) override;
    bool ScreenPass(int src, int dst, int mode, int extra = -1);
    void BakeStoneNormals();
    int daylightBuffer = -1;
    bool shadows = true;
    int debugView = 0;
    bool shadowKey = false, viewKey = false;
    void DrawDaylight();
    void SubAlphaDraw() override;
    void UpdateRelay();
    void DrawRelay();
    void DrawWorkshopLog();
    bool nearBench = false, logOpen = false;
    void UpdateWheelJob(Player* player);
    void DrawWheelFault();
    int wheelClank = -1, wheelClear = -1, wheelLock = -1;
    int wheelTick = -1;
    float sparks = 0, completion = 0, clearedFlash = 0;
    bool completionShown = false;
    int relayGate = -1;
    bool relayStartKey = false, relayExitKey = false;
    unsigned long long relayStart = 0, relayTime = 0, relayBest = 0;
    void SubPostDraw() override;
    int renderScale = 1;
    std::vector<Vector3> route;
    int routeFrame = -120; // Warm up at the first camera position.
    void SubPreUpdate() override;
    Vector3 playerStart = Vector3(-100, 83, 680);
    long long previousDraw = 0;
    std::ofstream samples;
};