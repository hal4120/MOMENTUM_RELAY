#include "HitSparkShader.h"

HitSparkShader::HitSparkShader() :
    EffectShader(VERTEX_SHADER_TYPE::HitSpark, PIXEL_SHADER_TYPE::HitSpark)
{
}

void HitSparkShader::SetParameters(float elapsedSeconds, float durationSeconds, float seed, bool critical)
{
    parameters.elapsedSeconds = elapsedSeconds;
    parameters.durationSeconds = durationSeconds;
    parameters.intensity = critical ? 5.2f : 4.0f;
    parameters.seed = seed;
    parameters.colorR = 1.0f;
    parameters.colorG = critical ? 0.14f : 0.085f;
    parameters.colorB = critical ? 0.025f : 0.012f;
}
