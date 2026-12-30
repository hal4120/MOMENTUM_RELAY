#pragma once

#include "../Common/CharacterBase/CharacterBase.h"

class MomentumActorBase;

class Player : public CharacterBase
{
    friend class GameScene;
    bool recordingLesson=false;
    const Vector3 spawnPosition;
    bool overRiver=false, swimming=false, waterLaunch=false;
    float riverY=0, swimTime=0, entrySpeed=0;
    bool UpdateSwimming();
    bool UsesLandMotion() const override { return !swimming && !waterLaunch; }
    int wakeModel = -1, wakeFace = -1; // GameScene が所有する接写用モデル
public:
    bool Swimming() const { return swimming; }
    bool WaterLaunch() const { return waterLaunch; }
    float EntrySpeed() const { return entrySpeed; }
    int SwimStroke() const { return GetAnimePlayType()-static_cast<int>(ANIME_TYPE::Max)-2; }
    float StrokeFrame() const { return GetAnimeStep(); }
    void SetRiver(bool inside,float height) { overRiver=inside; riverY=height; }
    void WakePose(float time);
    void GreetingPose(float time);
    void FaceDuringEvent(float yaw) { trans.SetRotation(Quaternion::FromRotationY(yaw)); }
    bool HasR15() const { return r15 && wakeModel < 0; }
    void PrepareRig(int buffer, float* params);
private:
    bool r15 = false;
    int thighs[2] = {-1,-1};
public:
    void SetWakeModel(int handle, int face = -1) { wakeModel = handle; wakeFace = face; }
    int DrawModelHandle() const { return wakeModel >= 0 ? wakeModel : trans.model; }
    void Draw() override;
    void DrawMomentumEffects() const;
    void DrawBendGuide(int screenWidth, int screenHeight) const;
    bool HoldingMomentum() const { return IsSteal(); }
    void ResetRelay(const Vector3& start, float yaw, bool resetUses = true);
    struct WorkLog { unsigned int taken = 0, given = 0, boosted = 0; };
    const WorkLog& GetWorkLog() const { return workLog; }
    unsigned int RelayUses() const { return relayUses; }
    const ActorBase* GroundActor() const { return groundActor; }
    explicit Player(const Vector3& start);
	~Player()override = default;

	// 読み込み
	void Load(void)override;

	// 当たり判定の通知
	void OnCollision(COLLIDER_TAG ownTag, const ColliderBase& other, const CollisionResult& result)override;

	char OnIcePostEffectSwitch(void) {
		if (prevIsOnIce == nowIsOnIce) { return -1; }

		return (char)nowIsOnIce;
	}

	// 最初のカメライベントの最中は操作を受け付けないようにするフラグ
	static bool isFirstCameraEvent;

private:
    struct MomentumPulse {
        unsigned long long start = 0;
        Vector3 point = Vector3(0.0f);
    };
    MomentumPulse intake, discharge, thrust;
    bool usePending = false;
    bool adjusting = false;
    unsigned long long usePressedAt = 0;
    Vector3 originalMomentum = Vector3(0.0f);
    float bendX = 0, bendY = 0;
    Vector3 bendRight, bendUp, bendForward;
    void UpdateBend();
    void PlayLocomotion(bool dash);
    float airborneFrames = 0.0f;
    void EndBend();
    WorkLog workLog;
    unsigned int relayUses = 0;
    const ActorBase* groundActor = nullptr;

	// 状態定義
	enum class STATE
	{
		None = -1,

		Idle,
		Move,
		Jump,

		Attack,

		Rolling,


		Max
	};

#pragma region アニメーション関係定義

	// アニメーションタイプ定義
	enum class ANIME_TYPE
	{
		None = -1,

		Idle,

		Walk,
		Run,

		JumpStart,
		JumpLoop,
		JumpEnd,

		Totta,

		Rolling,

		MomentumBoost,

		Max
	};

	// アニメーション再生速度テーブル
	float ANIME_SPEED_TABLE[(int)ANIME_TYPE::Max] =
	{
		1.0f,	// Idle

		1.12f,	// Walk
		1.2f,	// Run

		3.5f,	// JumpStart
		1.0f,	// JumpLoop
		3.0f,	// JumpEnd,

		5.0f,	// Totta

		2.1f,	// Rolling
		

		1.9f,	// MomentumBoost
	};

	// アニメーションループ再生フラグテーブル
	const bool ANIME_LOOP_TABLE[(int)ANIME_TYPE::Max] =
	{
		true,	// Idle

		true,	// Walk
		true,	// Run

		false,	// JumpStart
		true,	// JumpLoop
		false,	// JumpEnd

		false,	// Totta
		
		false,	// Rolling


		false,	// MomentumBoost
	};

	// アニメーションファイルパス
	const std::string ANIME_FILE_PATH = "Data/Model/Player/Animation/";

	// アニメーションの名前テーブル
	const std::string ANIME_NAME_TABLE[(int)ANIME_TYPE::Max] =
	{
		"Idle",				// Idle
		
		"Walk",				// Walk
		"Run",				// Run

		"JumpStart",		// JumpStart
		"JumpLoop",			// JumpLoop
		"JumpEnd",			// JumpEnd

		"Totta",			// Totta

		"RollDodge1",			// Rolling
		
		
		"MomentumBoost",				// MomentumBoost
	};

	// アニメーションファイル拡張子
	const std::string ANIME_FILE_EXTENSION = ".mv1";

#pragma endregion

	// デフォルトシェーダー
	void DefaultCreateShader(void);

	// 初期化処理
	void SubInit(void)override {

		// 待機状態に遷移
		ChangeState(STATE::Idle);

		isFirstCameraEvent = true;
	}

	void SubUpdate(void)override;
	void SubRelease(void)override;

	void UpdateFocusTarget();
	void UpdateMomentumInput();
	bool CanTargetMomentum(const MomentumActorBase* actor) const;
	MomentumActorBase* FindQuickMomentumTarget(unsigned long long now);
    // 直前の候補を短時間だけ保持。予告マーカーは取得対象とは別に管理する。
    unsigned long long quickVisibleAt = 0;
    Vector3 nextMarker = Vector3(0.0f);
    bool showNextMarker = false;
	void SetMomentumTarget(MomentumActorBase* actor);
	bool TransferMomentum(bool toSelf);
	void StartMomentumAim();
	void EndMomentumAim();

	bool momentumPressPending = false;
	bool momentumAiming = false;
	unsigned long long momentumPressTime = 0;

	void SubOnPushed(COLLIDER_TAG ownTag, const ColliderBase& other, const Vector3& pushVec)override;

	bool nowIsOnIce = false;
	bool prevIsOnIce = false;

	// 回避無敵判定
	bool isInvincble = false;

	// 勢い操作を実行するターゲット
	MomentumActorBase* target;

	// 奪って保持している勢い
	Vector3 stealVelocity;
	// 奪って保持している勢いの元の持ち主
	MomentumActorBase* stealSource;

	// 今勢いを保持しているか（true = している、false = していない）
	bool IsSteal(void)const { return (stealVelocity != 0.0f && stealSource != nullptr); }
};