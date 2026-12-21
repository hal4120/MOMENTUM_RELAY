#include "CanalActor.h"
#include "CityMap.h"
#include "../Common/Collider/BoxCollider.h"
#include "../Common/Collider/SphereCollider.h"
#include <algorithm>

namespace {
    Vector3 World(const Vector3& point) {
        return (point - Vector3(125,0,100)) * 150.0f + Vector3(-264,0,712);
    }
}

void CanalActor::Load()
{
    SetColliderMobility(COLLIDER_MOBILITY::Movable);
    EnablePhysics();
    auto* body = GetPhysicsBody();
    body->SetMode(PhysicsBody::MotionMode::Kinematic);
    body->SetGravityEnabled(false);
    body->SetRotationEnabled(false);

    const auto& d = map.drives[index];
    center = d.center;
    if (d.kind == "Rail") {
        radius = d.radius * 150.0f;
        AddCollider(new SphereCollider(COLLIDER_TAG::Pendulum, radius));
    } else {
        Vector3 size = d.size * 150.0f;
        auto tag = COLLIDER_TAG::Pendulum;
        for (const auto& deck : map.platforms) {
            if (deck.drive != index) continue;
            center = (deck.center - Vector3(-264,0,712)) / 150.0f + Vector3(125,0,100);
            size = deck.size;
            tag = COLLIDER_TAG::Stage;
        }
        AddCollider(new BoxCollider(tag, size));
        // A wheel's centre can be stationary. Sample a point on its rim.
        if (d.kind != "Travel" && (center-d.pivot).Cross(d.axis).Length() < .1f) {
            Vector3 ref = std::abs(d.axis.y) < .9f ? Vector3::Yonly(1) : Vector3::Zonly(1);
            sample = d.axis.Cross(ref).Normalized() * ((std::max)({size.x,size.y,size.z}) / 300.0f);
        }
    }
    SubUpdate();
    trans.prevPos = trans.pos;
}

void CanalActor::SubUpdate()
{
    const auto& clock = map.clocks[map.drives[index].group];
    Vector3 point = center, velocity(0);
    Quaternion rotation;
    for (int i = static_cast<int>(index); i >= 0; i = map.drives[i].parent) {
        const auto& d = map.drives[i];
        point = d.pivot + d.offset + d.rotation.Rotate(point - d.pivot);
        rotation = d.rotation * rotation;
        velocity = d.rotation.Rotate(velocity) + d.velocity +
            d.omega.Cross(point + rotation.Rotate(sample) - d.pivot);
    }
    trans.pos = World(point);
    trans.rotation = rotation;
    nominal = velocity * (150.0f / 60.0f);
    auto* body = GetPhysicsBody();
    body->SetFrozen(clock.frozen);
    body->SetVelocity(clock.frozen ? Vector3(0) : nominal * clock.rate);
}

Vector3 CanalActor::VelSteal()
{
    map.clocks[map.drives[index].group].frozen = true;
    return MomentumActorBase::VelSteal();
}

void CanalActor::VelGive(const Vector3& velocity)
{
    auto& clock = map.clocks[map.drives[index].group];
    clock.frozen = false;
    clock.rate = nominal.LengthSq() > .0001f && velocity.LengthSq() > .0001f
        ? std::clamp(velocity.Dot(nominal) / nominal.LengthSq(), -3.0f, 3.0f) : 1.0f;
    MomentumActorBase::VelGive(nominal * clock.rate);
}

MomentumActorBase::MomentumIndicatorPlacement CanalActor::GetMomentumIndicatorPlacement() const
{
    return {trans.pos + trans.rotation.Rotate(sample) * 150.0f, 1.0f, radius};
}

void CanalActor::OnTargeted()
{
    targeted = map.clocks[map.drives[index].group].selected = true;
    MomentumActorBase::OnTargeted();
}

void CanalActor::OnUntargeted()
{
    targeted = map.clocks[map.drives[index].group].selected = false;
    MomentumActorBase::OnUntargeted();
}

void CanalActor::SubDraw()
{
    if (targeted) map.Draw(map.drives[index].group);
}
