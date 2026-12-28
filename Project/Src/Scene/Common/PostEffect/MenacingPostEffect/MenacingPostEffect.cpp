#include "MenacingPostEffect.h"

MenacingPostEffect::MenacingPostEffect(float intensity, float shakeStrength, float moveSpeed)
    : ParameterPostEffect(PIXEL_SHADER_TYPE::Menacing, "Data/Image/Effect/Go.png")
{
    parameters = { 0.0f, intensity, shakeStrength, moveSpeed };
}

void MenacingPostEffect::Update()
{
    parameters.time += 1.0f / 60.0f;
}
