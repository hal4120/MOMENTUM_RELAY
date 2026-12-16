#pragma once
#include "EffectBase.h"

class MomentumArrowShader;

class MomentumArrowEffect final : public EffectBase
{
public:
    MomentumArrowEffect() : EffectBase(0.0f) {}
    void DrawArrow(const Vector3& origin, const Vector3& direction, float length, float speed);

private:
    void DefaultCreateShader() override;
    void SubDraw() override;

    MomentumArrowShader* arrowShader = nullptr;
    Vector3 direction;
    float length = 0.0f;
    float radiusScale = 1.0f;
    long long animationStart = 0;
    long long previousDrawTime = 0;
    float motionCycle = 0.0f;
};
