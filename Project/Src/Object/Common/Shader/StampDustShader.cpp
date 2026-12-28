#include "StampDustShader.h"

StampDustShader::StampDustShader() :
    EffectShader(VERTEX_SHADER_TYPE::StampDust, PIXEL_SHADER_TYPE::StampDust)
{
}

void StampDustShader::SetParameters(float elapsedSeconds, float durationSeconds)
{
    parameters.elapsedSeconds = elapsedSeconds;
    parameters.durationSeconds = durationSeconds;
    parameters.intensity = 1.8f;
    parameters.renderMode = 0.0f;
}
