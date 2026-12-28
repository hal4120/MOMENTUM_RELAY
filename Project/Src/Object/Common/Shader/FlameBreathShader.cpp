#include "FlameBreathShader.h"

FlameBreathShader::FlameBreathShader() :
    EffectShader(VERTEX_SHADER_TYPE::FlameBreath, PIXEL_SHADER_TYPE::FlameBreath)
{
}

void FlameBreathShader::SetParameters(float elapsedSeconds, float durationSeconds,
    float intensity, float flowSpeed, unsigned int color, float seed)
{
    parameters.elapsedSeconds = elapsedSeconds;
    parameters.durationSeconds = durationSeconds;
    parameters.intensity = intensity;
    parameters.flowSpeed = flowSpeed;
    parameters.colorR = static_cast<float>((color >> 16) & 0xff) / 255.0f;
    parameters.colorG = static_cast<float>((color >> 8) & 0xff) / 255.0f;
    parameters.colorB = static_cast<float>(color & 0xff) / 255.0f;
    parameters.seed = seed;
}
