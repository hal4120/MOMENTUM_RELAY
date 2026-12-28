#include "DustBurstShader.h"

DustBurstShader::DustBurstShader() :
    EffectShader(VERTEX_SHADER_TYPE::DustBurst, PIXEL_SHADER_TYPE::DustBurst)
{
}

void DustBurstShader::SetParameters(float elapsed, float opacity, float seed, unsigned int color,
    float clearProgress, const Vector3& origin, float radius)
{
    parameters = {elapsed, opacity, seed, 0.0f,
        static_cast<float>((color >> 16) & 255) / 255.0f,
        static_cast<float>((color >> 8) & 255) / 255.0f,
        static_cast<float>(color & 255) / 255.0f, clearProgress,
        origin.x, origin.y, origin.z, radius};
}
