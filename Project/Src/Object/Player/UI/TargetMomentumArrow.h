#pragma once

#include "../../Common/ActorBase/ActorBase.h"
#include "../../Common/Shader/MomentumArrowShader.h"

class MomentumActorBase;

// 選択中のターゲットの速度を、ワールド空間に矢印で表示する。
class TargetMomentumArrow final : public ActorBase
{
public:
    explicit TargetMomentumArrow(MomentumActorBase* const& target) : target(target) {}

    void Load(void) override;
    void Draw(void) override;

private:
    void SubInit(void) override;
    void SubRelease(void) override;

    MomentumArrowShader arrowShader;

    MomentumActorBase* const& target;
};
