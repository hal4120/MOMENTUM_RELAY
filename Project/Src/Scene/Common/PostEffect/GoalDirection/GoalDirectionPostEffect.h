#pragma once
#include "../PostEffectBase.h"

struct GoalDirectionParameters
{
    float time, intensity, flashSpeed, padding;
};
static_assert(sizeof(GoalDirectionParameters) == 16);

// ÉSÅ[Éãàƒì‡
class GoalDirectionPostEffect : public ParameterPostEffect<GoalDirectionParameters>
{
public:
    GoalDirectionPostEffect();
    void Update() override;
    bool IsFinished() const override { return finished; }
    void Finish() { finished = true; }

private:
    void OnInit() override { finished = false; parameters.time = 0.0f; }
    bool finished = false;
};
