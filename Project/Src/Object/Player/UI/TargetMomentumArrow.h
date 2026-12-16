#pragma once

#include "../../Common/Effect/MomentumArrowEffect.h"

class MomentumActorBase;

class TargetMomentumArrow final : public ActorBase
{
public:
    explicit TargetMomentumArrow(MomentumActorBase* const& target);
    void Load() override {}
    void Draw() override;

private:
    void SubInit() override;
    void SubUpdate() override;
    void SubRelease() override;

    MomentumArrowEffect arrowEffect;
    MomentumActorBase* const& target;
};
