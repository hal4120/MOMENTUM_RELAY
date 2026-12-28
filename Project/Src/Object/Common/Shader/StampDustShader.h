#pragma once

#include "EffectShaderBase.h"

struct StampDustParameters
{
    float elapsedSeconds;
    float durationSeconds;
    float intensity;
    float renderMode;
};
static_assert(sizeof(StampDustParameters) == 16);

// 砂埃の半透明描画と、赤いオーラの加算描画を切り替える。
class StampDustShader : public EffectShader<StampDustParameters>
{
public:
    StampDustShader();
    void SetParameters(float elapsedSeconds, float durationSeconds);
    void SetRenderMode(float mode) { parameters.renderMode = mode; }
};
