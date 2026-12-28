#pragma once

#include "EffectShaderBase.h"

struct RushAuraParameters
{
    float elapsedSeconds;
    float intensity;
    float flowSpeed;
    float padding0;
    float colorR;
    float colorG;
    float colorB;
    float padding1;
};
static_assert(sizeof(RushAuraParameters) == 32);

// 共有VS/PSと、オーラごとの時間・流速・色を持つ定数バッファを管理する。
class RushAuraShader : public EffectShader<RushAuraParameters>
{
public:
    RushAuraShader();
    void SetParameters(float elapsedSeconds, float intensity, float flowSpeed, unsigned int color);
};
