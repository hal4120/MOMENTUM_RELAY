#pragma once
#include "../PostEffectBase.h"

struct PurpleFlameParameters
{
    float time, intensity, flameHeight, flameSpeed;
};
static_assert(sizeof(PurpleFlameParameters) == 16);

// Ž‡‚Ì‰Š
class PurpleFlamePostEffect : public ParameterPostEffect<PurpleFlameParameters>
{
public:
    PurpleFlamePostEffect(float intensity, float flameHeight, float flameSpeed);
    void Update() override;
};
