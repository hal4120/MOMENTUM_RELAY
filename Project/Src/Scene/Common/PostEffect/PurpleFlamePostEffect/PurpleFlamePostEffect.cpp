#include "PurpleFlamePostEffect.h"

PurpleFlamePostEffect::PurpleFlamePostEffect(float intensity, float flameHeight, float flameSpeed)
    : ParameterPostEffect(PIXEL_SHADER_TYPE::PurpleFlame)
{
    parameters = { 0.0f, intensity, flameHeight, flameSpeed };
}

void PurpleFlamePostEffect::Update()
{
    parameters.time += 1.0f / 60.0f;
}
