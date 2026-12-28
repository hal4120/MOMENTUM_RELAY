#pragma once

#include "EffectShaderBase.h"

struct HitSparkParameters
{
    float elapsedSeconds;
    float durationSeconds;
    float intensity;
    float seed;
    float colorR;
    float colorG;
    float colorB;
    float padding;
};
static_assert(sizeof(HitSparkParameters) == 32);

// 衝突点で発生する閃光・衝撃輪・火花の描画パラメーター。
class HitSparkShader : public EffectShader<HitSparkParameters>
{
public:
    HitSparkShader();
    void SetParameters(float elapsedSeconds, float durationSeconds, float seed, bool critical);
};
