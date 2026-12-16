#include "TargetMomentumArrow.h"

#include <algorithm>
#include "../../Common/MomentumActorBase/MomentumActorBase.h"
#include "../../Common/PhysicsBody/PhysicsBody.h"

TargetMomentumArrow::TargetMomentumArrow(MomentumActorBase* const& target) : target(target)
{
    SetDrawType(ACTOR_DRAW_TYPE::Alpha);
}

void TargetMomentumArrow::SubInit()
{
    arrowEffect.Init();
    arrowEffect.Restart();
}

void TargetMomentumArrow::SubUpdate()
{
    arrowEffect.Update();
}

void TargetMomentumArrow::SubRelease()
{
    arrowEffect.Release();
}

void TargetMomentumArrow::Draw()
{
    if (!target) { return; }

    const PhysicsBody* body = target->GetPhysicsBody();
    if (!body) { return; }

    const Vector3 velocity = body->GetVelocity();
    const float speed = velocity.Length();
    if (speed <= 0.01f) { return; }

    const Vector3 direction = velocity / speed;
    const auto placement = target->GetMomentumIndicatorPlacement();
    const Vector3 origin = placement.position + direction * placement.forwardOffset;
    const float length = 155.0f * std::clamp(speed / 22.0f, 0.45f, 1.5f)
        * placement.sizeMultiplier;
    arrowEffect.DrawArrow(origin, direction, length, speed);
}
