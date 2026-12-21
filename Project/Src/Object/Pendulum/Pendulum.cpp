#include "Pendulum.h"

#include <algorithm>
#include <cmath>
#include <stdexcept>
#include "../Common/Collider/SphereCollider.h"

Pendulum::Pendulum(const PendulumDefinition& definition) :
    definition(definition),
    angle(definition.initialAngle * DX_PI_F / 180.0f),
    angularVelocity(0.0f)
{
    if (definition.length <= definition.ballRadius || definition.ballRadius <= 0.0f) {
        throw std::invalid_argument("Invalid pendulum dimensions.");
    }
    trans.scale = definition.scale;
    // Transform applies the model scale when drawing.
    trans.centerDiff = Vector3::Yonly(definition.localLength);
    if (definition.period > 0) angle = 0;
    UpdatePose();
    trans.prevPos = trans.pos;
}

void Pendulum::Load(void)
{
    const int previousAsync = GetUseASyncLoadFlag();
    SetUseASyncLoadFlag(FALSE);
    trans.model = MV1LoadModel(definition.modelPath.c_str());
    SetUseASyncLoadFlag(previousAsync);
    if (trans.model < 0) {
        throw std::runtime_error("Failed to load pendulum model: " + definition.modelPath);
    }

    SetColliderMobility(COLLIDER_MOBILITY::Movable);
    EnablePhysics();
    GetPhysicsBody()->SetMode(PhysicsBody::MotionMode::Kinematic);
    GetPhysicsBody()->SetGravityEnabled(false);
    GetPhysicsBody()->SetRotationEnabled(false);
    GetPhysicsBody()->SetRestitution(0.0f);
    AddCollider(new SphereCollider(COLLIDER_TAG::Pendulum, definition.ballRadius));
}

void Pendulum::SubUpdate(void)
{
    if (GetPhysicsBody()->IsFrozen()) { return; }
    const float timeScale = TimeScale::Get();
    if (timeScale <= 0.0f) { return; }

    // U‚èŽq‚Ì—h‚ê‚ÆA‚»‚±‚©‚ç’D‚¦‚é¨‚¢‚Ì‹­‚³‚ð’²®‚·‚éB
    constexpr float swingGravity = 1.4f;
    if (definition.period > 0) {
        seconds += timeScale * rate / 60.0;
        const double phase = 2 * DX_PI_F * (definition.phase + seconds / definition.period);
        const float half = definition.swingDegrees * DX_PI_F / 360.0f;
        angle = half * static_cast<float>(1 - std::cos(phase));
        angularVelocity = half * static_cast<float>(std::sin(phase)) * 2 * DX_PI_F * rate / (60 * definition.period);
        rate += (1 - rate) * (std::min)(1.0f, timeScale / 45.0f);
    } else {
        angularVelocity -= (swingGravity / definition.length) * std::sin(angle) * timeScale;
        angle += angularVelocity * timeScale;
    }
    UpdatePose();

    const Vector3 tangent(std::cos(angle), std::sin(angle), 0.0f);
    GetPhysicsBody()->SetVelocity(definition.rotation.Rotate(tangent) *
        (definition.length * angularVelocity));
}

void Pendulum::VelGive(const Vector3& velocity)
{
    const Vector3 tangent = definition.rotation.Rotate(
        Vector3(std::cos(angle), std::sin(angle), 0.0f));
    if (definition.period > 0 && velocity.LengthSq() > .0001f && std::abs(angularVelocity) > .00001f)
        rate = std::clamp(rate * velocity.Dot(tangent) / (angularVelocity * definition.length), -3.0f, 3.0f);
    angularVelocity = velocity.Dot(tangent) / definition.length;
    // The hinge absorbs the component that cannot move along the swing arc.
    GetPhysicsBody()->GiveVelocity(tangent * velocity.Dot(tangent));
}

MomentumActorBase::MomentumIndicatorPlacement Pendulum::GetMomentumIndicatorPlacement() const
{
    // UpdatePose sets trans.pos to the center of the pendulum ball.
    return { trans.pos, 1.3f, definition.ballRadius };
}

void Pendulum::UpdatePose(void)
{
    trans.rotation = definition.rotation * Quaternion::FromRotationZ(angle);
    trans.pos = definition.pivot + trans.rotation.Rotate(Vector3::Yonly(-definition.length));
}
