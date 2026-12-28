#pragma once
#include "../PostEffectBase.h"

struct FocusLinesParameters
{
    float time, intensity, speed, lineCount;
};
static_assert(sizeof(FocusLinesParameters) == 16);

// W’†ü
class FocusLinesPostEffect : public ParameterPostEffect<FocusLinesParameters>
{
public:
    FocusLinesPostEffect(float intensity, float speed, float lineCount);
    void Update() override;
};
