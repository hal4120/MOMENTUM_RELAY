#pragma once
#include "../PostEffectBase.h"

struct CRTParameters
{
    float time, intensity, distortion, scanLineStrength;
};
static_assert(sizeof(CRTParameters) == 16);

// ƒuƒ‰ƒEƒ“ŠÇ
class CRTPostEffect : public ParameterPostEffect<CRTParameters>
{
public:
    CRTPostEffect(float intensity, float distortion);
    void Update() override;
};
