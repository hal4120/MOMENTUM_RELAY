#pragma once

#include "../ActorBase/ActorBase.h"

// 勢いの奪取・付与の対象になるアクターの共通基底。
class MomentumActorBase : public ActorBase
{
public:
	using ActorBase::ActorBase;

	struct MomentumIndicatorPlacement
	{
		Vector3 position;
		float sizeMultiplier;
		float forwardOffset = 0.0f;
	};

	virtual MomentumIndicatorPlacement GetMomentumIndicatorPlacement() const
	{
		return { trans.pos, 1.0f };
	}

	// 現在の勢いを返し、奪取元の物理更新を停止する。
	virtual Vector3 VelSteal(void);
    virtual bool CanTakeMomentum() const { return true; }
    virtual void OnSelfBoost() {}
    virtual float UpwardBoostLimit() const { return 32.f; }
    virtual bool InspectionTarget(const Vector3&) const { return false; }
    virtual bool CanReceiveMomentum() const { return true; }
	// 勢いを受け取り、停止していた物理更新を再開する。
	virtual void VelGive(const Vector3& vel);
	// 選択されたときにリムライトを表示する。
	virtual void OnTargeted();
	// 選択から外れたときに既定のシェーダーへ戻す。
	virtual void OnUntargeted();
};
