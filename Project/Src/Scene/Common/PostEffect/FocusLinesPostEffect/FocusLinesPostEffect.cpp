#include "FocusLinesPostEffect.h"

FocusLinesPostEffect::FocusLinesPostEffect(float intensity, float speed, float lineCount)
    : ParameterPostEffect(PIXEL_SHADER_TYPE::FocusLines)
{
    parameters = { 0.0f, intensity, speed, lineCount };
}

void FocusLinesPostEffect::Update()
{
    parameters.time += 1.0f / 60.0f;
}
