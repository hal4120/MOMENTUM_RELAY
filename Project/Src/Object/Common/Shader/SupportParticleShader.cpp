#include "SupportParticleShader.h"

SupportParticleShader::SupportParticleShader() :
    EffectShader(VERTEX_SHADER_TYPE::SupportParticle, PIXEL_SHADER_TYPE::SupportParticle)
{
}

void SupportParticleShader::SetParameters(float elapsedSeconds, float durationSeconds, unsigned int color)
{
    parameters.elapsedSeconds = elapsedSeconds;
    parameters.durationSeconds = durationSeconds;
    parameters.intensity = 1.5f;
    parameters.colorR = static_cast<float>((color >> 16) & 0xff) / 255.0f;
    parameters.colorG = static_cast<float>((color >> 8) & 0xff) / 255.0f;
    parameters.colorB = static_cast<float>(color & 0xff) / 255.0f;
}
