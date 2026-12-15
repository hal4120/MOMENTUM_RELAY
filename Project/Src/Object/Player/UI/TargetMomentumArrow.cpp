#include "TargetMomentumArrow.h"

#include <algorithm>
#include "../../Common/MomentumActorBase/MomentumActorBase.h"
#include "../../Common/PhysicsBody/PhysicsBody.h"

void TargetMomentumArrow::Load(void)
{
    trans.LoadModel("MomentumIndicatorArrow/MomentumIndicatorArrow");
}

void TargetMomentumArrow::SubInit(void)
{
    arrowShader.Init(trans.model);
    trans.animationOffset = Vector3::Xonly(-arrowShader.GetTailX());
}

void TargetMomentumArrow::SubRelease(void)
{
    arrowShader.Release();
}

void TargetMomentumArrow::Draw(void)
{
    if (!target || trans.model < 0) { return; }

    const PhysicsBody* body = target->GetPhysicsBody();
    if (!body) { return; }

    // 描画時点の速度を参照して、振り子が折り返す方向もすぐに表示に反映する。
    const Vector3 velocity = body->GetVelocity();
    const float speed = velocity.Length();
    if (speed <= 0.01f) { return; }

    const Vector3 direction = velocity / speed;
    const Vector3 modelForward = Vector3::Xonly(1.0f);
    const Vector3 axis = modelForward.Cross(direction);
    const float dot = modelForward.Dot(direction);
    if (dot < -0.99999f) {
        trans.rotation = Quaternion::FromRotationY(DX_PI_F);
    } else {
        trans.rotation = Quaternion(axis.x, axis.y, axis.z, 1.0f + dot).Normalized();
    }

    const auto placement = target->GetMomentumIndicatorPlacement();
    trans.pos = placement.position + direction * placement.forwardOffset;
    trans.scale = Vector3(std::clamp(speed / 22.0f, 0.45f, 1.5f), 0.7f, 0.7f)
        * placement.sizeMultiplier;

    arrowShader.Draw(trans, speed);
}
