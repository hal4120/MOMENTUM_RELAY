#include "CRTPostEffect.h"

CRTPostEffect::CRTPostEffect(float intensity, float distortion)
    : ParameterPostEffect(PIXEL_SHADER_TYPE::CRT)
{
    parameters = { 0.0f, intensity, distortion, 0.15f };
}

void CRTPostEffect::Update()
{
    parameters.time += 1.0f / 60.0f;
}
