#pragma once
#include "../PostEffectBase.h"

struct MenacingParameters
{
    float time, intensity, shakeStrength, moveSpeed;
};
static_assert(sizeof(MenacingParameters) == 16);

// —h‚ê‚é‹[‰¹•¶Žš
class MenacingPostEffect : public ParameterPostEffect<MenacingParameters>
{
public:
    MenacingPostEffect(float intensity, float shakeStrength, float moveSpeed);
    void Update() override;
};
