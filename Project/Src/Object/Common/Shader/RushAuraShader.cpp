#include "RushAuraShader.h"

RushAuraShader::RushAuraShader() :
    EffectShader(VERTEX_SHADER_TYPE::RushAura, PIXEL_SHADER_TYPE::RushAura, Stage::VertexAndPixel)
{
}

void RushAuraShader::SetParameters(float elapsedSeconds, float intensity, float flowSpeed, unsigned int color)
{
    parameters.elapsedSeconds = elapsedSeconds;
    parameters.intensity = intensity;
    parameters.flowSpeed = flowSpeed;
    parameters.colorR = static_cast<float>((color >> 16) & 0xff) / 255.0f;
    parameters.colorG = static_cast<float>((color >> 8) & 0xff) / 255.0f;
    parameters.colorB = static_cast<float>(color & 0xff) / 255.0f;
}
