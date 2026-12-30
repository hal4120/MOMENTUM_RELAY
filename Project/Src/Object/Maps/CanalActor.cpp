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
    if (d.kind == "Jet") SetContactResponseEnabled(false);
    if (d.radius > 0) {
        radius = d.radius * 150.0f;
        AddCollider(new SphereCollider(COLLIDER_TAG::Pendulum, radius));
    } else {
        Vector3 size = d.size * 150.0f;
        auto tag = (d.kind == "Shutter" || index==map.bridge || index==map.shortcut || index==map.cart) ? COLLIDER_TAG::Stage : COLLIDER_TAG::Pendulum;
        for (const auto& deck : map.platforms) {
            if (deck.drive != index) continue;
            center = (deck.center - Vector3(-264,0,712)) / 150.0f + Vector3(125,0,100);
            size = deck.size;
            tag = COLLIDER_TAG::Stage;
        }
        AddCollider(new BoxCollider(tag, size));
        if (index==map.bridge) {
            for (const auto& b : map.bridgeRails)
                AddCollider(new BoxCollider(COLLIDER_TAG::Stage,b.size*150.f,(b.center-center)*150.f,b.rotation));
        }
        // A wheel's centre can be stationary. Sample a point on its rim.
        if (d.kind != "Travel" && !(map.HasCommute() && index>=map.shuttle && index<=map.shortcut) && (center-d.pivot).Cross(d.axis).Length() < .1f) {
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
    Quaternion rotation = map.drives[index].colliderRotation;
    for (int i = static_cast<int>(index); i >= 0; i = map.drives[i].parent) {
        const auto& d = map.drives[i];
        point = d.pivot + d.offset + d.rotation.Rotate(point - d.pivot);
        rotation = d.rotation * rotation;
        velocity = d.rotation.Rotate(velocity) + d.velocity +
            d.omega.Cross(point + (d.rim ? Vector3::Yonly(d.radius) : rotation.Rotate(sample)) - d.pivot);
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
    auto taken = MomentumActorBase::VelSteal();
    // 点検リフトは上昇中のどの位置で奪っても足場へ届くようにする。
    if (map.drives[index].serviceLift && taken.y > 0.f)
        taken.y = UpwardBoostLimit() / 2.5f;
    return taken;
}

bool CanalActor::CanTakeMomentum() const
{
    // 下りで奪うと足元に押し付けられるので、通勤用の荷台は上りだけ案内する。
    return index!=map.hoist || GetPhysicsBody()->GetVelocity().y>0;
}

void CanalActor::OnSelfBoost()
{
    if (index==map.hoist && map.clocks[map.drives[map.bridge].group].seconds>=1.35)
        map.launched=true;
}

float CanalActor::UpwardBoostLimit() const
{
    return map.drives[index].serviceLift ? 42.5f : MomentumActorBase::UpwardBoostLimit();
}

bool CanalActor::InspectionTarget(const Vector3& p) const
{
    return index == map.upperWheel && map.OnInspectionDeck(p) &&
        (map.wheelJob == CityMap::WheelJob::Fault || map.wheelJob == CityMap::WheelJob::Cleared);
}

bool CanalActor::CanReceiveMomentum() const
{
    const auto& drive = map.drives[index];
    if (index == map.workshopFan && map.shutterDrive >= 0 &&
        map.clocks[map.drives[map.shutterDrive].group].frozen) return false;
    if (index==map.cart) return map.cartSpeed==0 && map.clocks[map.drives[map.shuttle].group].frozen;
    if (index==map.bridge || index==map.shortcut || (map.HasCommute() && index==map.workshopControl)) return false;
    if (drive.kind == "Shutter") return false;
    return drive.kind != "ShutterControl" || map.clocks[drive.group].frozen;
}

void CanalActor::VelGive(const Vector3& velocity)
{
    const auto& drive = map.drives[index];
    if (index==map.cart) {
        // 付与方向に応じて両端のどちらかの解除板を押す。
        if (map.cartSpeed==0 && velocity.z!=0) {
            map.cartSpeed=std::copysign(std::clamp(std::abs(velocity.z)/2.5f,2.f,5.f),velocity.z);
            map.clocks[drive.group].frozen=false;
        }
        return;
    }
    if (drive.kind == "ShutterControl") {
        // 一度だけ開放。付与速度を装置自身の移動速度にはしない。
        if (velocity.LengthSq() > 0) map.clocks[drive.group].frozen = false;
        return;
    }
    auto& clock = map.clocks[map.drives[index].group];
    // 自分に使用した場合の自動再開（速度ゼロ）は納品扱いにしない。
    if (index == map.upperWheel && map.wheelJob == CityMap::WheelJob::Cleared &&
        clock.frozen && velocity.LengthSq() > 0.f) map.wheelJob = CityMap::WheelJob::Done;
    clock.frozen = false;
    clock.rate = nominal.LengthSq() > .0001f && velocity.LengthSq() > .0001f
        ? std::clamp(velocity.Dot(nominal) / nominal.LengthSq(), -3.0f, 3.0f) : 1.0f;
    MomentumActorBase::VelGive(nominal * clock.rate);
}

MomentumActorBase::MomentumIndicatorPlacement CanalActor::GetMomentumIndicatorPlacement() const
{
    if (map.drives[index].rim) return {trans.pos + Vector3::Yonly(radius), 1.0f};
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
