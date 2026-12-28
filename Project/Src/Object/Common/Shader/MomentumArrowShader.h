#pragma once
#include "EffectShaderBase.h"

struct MomentumArrowParameters {
    float strength = 0.0f;
    float elapsed = 0.0f;
    float halo = 0.0f;
    float motionCycle = 0.0f;
};
static_assert(sizeof(MomentumArrowParameters) == 16);

class MomentumArrowShader final : public EffectShader<MomentumArrowParameters>
{
public:
    MomentumArrowShader();
    // –îˆó‚Ì“Ç‚İ‚İ‚É¸”s‚µ‚Ä‚à¨‚¢‚Ì‘€ì‚Í‘±‚¯‚ç‚ê‚é‚æ‚¤‚É‚·‚éB
    void Init() override { TryInit(); }
    void SetParameters(float strength, float elapsedSeconds, float motionCycle, bool isHalo);
};
