#pragma once

#include "ShaderBase.h"

struct Transform;

class MomentumArrowShader : private ShaderBase
{
public:
    void Init(int model);
    void Draw(Transform& transform, float speed);
    void Release() override;

    float GetTailX() const { return tailX; }

private:
    int constantBuffer = -1;
    float tailX = 0.0f;
    float inverseLength = 0.0f;
    long long startTime = 0;
};
