#pragma once

#include "../Common/MomentumActorBase/MomentumActorBase.h"
#include "PendulumDefinition.h"

class Pendulum : public MomentumActorBase
{
public:
    explicit Pendulum(const PendulumDefinition& definition);
    void Load(void) override;
    void VelGive(const Vector3& velocity) override;
    MomentumIndicatorPlacement GetMomentumIndicatorPlacement() const override;

private:
    void SubUpdate(void) override;
    void UpdatePose(void);

    PendulumDefinition definition;
    float angle;
    float angularVelocity;
    double seconds = 0;
    float rate = 1;
};
