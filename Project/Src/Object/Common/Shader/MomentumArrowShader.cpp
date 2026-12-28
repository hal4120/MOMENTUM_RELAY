#include "MomentumArrowShader.h"

MomentumArrowShader::MomentumArrowShader() :
    EffectShader(VERTEX_SHADER_TYPE::MomentumArrow, PIXEL_SHADER_TYPE::MomentumArrow)
{
}

void MomentumArrowShader::SetParameters(float strength, float elapsedSeconds, float motionCycle, bool isHalo)
{
    parameters.strength = strength;
    parameters.elapsed = elapsedSeconds;
    parameters.motionCycle = motionCycle;
    parameters.halo = isHalo ? 1.0f : 0.0f;
}
