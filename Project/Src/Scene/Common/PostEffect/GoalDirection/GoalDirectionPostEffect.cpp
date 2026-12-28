#include "GoalDirectionPostEffect.h"

GoalDirectionPostEffect::GoalDirectionPostEffect()
    : ParameterPostEffect(PIXEL_SHADER_TYPE::GoalDirection, "Data/Image/Effect/GoalDirectionText.png")
{
    parameters = { 0.0f, 1.0f, 2.6f, 0.0f };
}

void GoalDirectionPostEffect::Update()
{
    if (!finished) parameters.time += 1.0f / 60.0f;
}
