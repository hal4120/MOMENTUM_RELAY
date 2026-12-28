#include "ExplosionShader.h"

ExplosionShader::ExplosionShader(float durationSeconds, float intensity, float seed,
    unsigned int color) :
    EffectShader(VERTEX_SHADER_TYPE::PurpleExplosion, PIXEL_SHADER_TYPE::PurpleExplosion)
{
    parameters.durationSeconds = durationSeconds;
    parameters.intensity = intensity;
    parameters.seed = seed;
    SetColor(color);
}

void ExplosionShader::SetColor(unsigned int rgb)
{
    parameters.colorR = static_cast<float>((rgb >> 16) & 0xff) / 255.0f;
    parameters.colorG = static_cast<float>((rgb >> 8) & 0xff) / 255.0f;
    parameters.colorB = static_cast<float>(rgb & 0xff) / 255.0f;
}
