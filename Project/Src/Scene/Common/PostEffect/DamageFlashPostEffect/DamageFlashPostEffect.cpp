#include "DamageFlashPostEffect.h"
#include "../../../../Manager/TimeScale/TimeScale.h"
#include <algorithm>

DamageFlashPostEffect::DamageFlashPostEffect(float intensity, float edgeStrength, float duration)
    : ParameterPostEffect(PIXEL_SHADER_TYPE::DamageFlash),
      initialIntensity((std::max)(0.0f, intensity)), duration((std::max)(0.0f, duration))
{
    parameters = { initialIntensity, edgeStrength, {} };
}

void DamageFlashPostEffect::Update()
{
    elapsedTime += TimeScale::Get();
    const float rate = duration > 0.0f ? (std::min)(elapsedTime / duration, 1.0f) : 1.0f;
    const float fade = 1.0f - rate;
    parameters.intensity = initialIntensity * fade * fade;
}
