#pragma once

#include "../Common/CharacterBase/CharacterBase.h"

class MomentumActorBase;

class Player : public CharacterBase
{
    const Vector3 spawnPosition;
public:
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

		Swim,

		Max
	};

	// アニメーション再生速度テーブル
	float ANIME_SPEED_TABLE[(int)ANIME_TYPE::Max] =
	{
		0.5f,	// Idle

		0.75f,	// Walk
		1.25f,	// Run

		2.0f,	// JumpStart
		0.5f,	// JumpLoop
		2.5f,	// JumpEnd,

		5.0f,	// Totta

		2.5f,	// Rolling
		

		1.0f,	// Swim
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


		true,	// Swim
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

		"Rolling",			// Rolling
		
		
		"Swim",				// Swim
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

	void UpdateMomentumInput();
	bool CanTargetMomentum(const MomentumActorBase* actor) const;
	MomentumActorBase* FindQuickMomentumTarget() const;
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