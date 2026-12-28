#pragma once

#include "EffectShaderBase.h"

struct SupportParticleParameters
{
    float elapsedSeconds;
    float durationSeconds;
    float intensity;
    float padding0;
    float colorR;
    float colorG;
    float colorB;
    float padding1;
};
static_assert(sizeof(SupportParticleParameters) == 32);

// 回復・バフ共通の、色を指定できるパーティクル用シェーダー。
class SupportParticleShader : public EffectShader<SupportParticleParameters>
{
public:
    SupportParticleShader();
    void SetParameters(float elapsedSeconds, float durationSeconds, unsigned int color);
};
