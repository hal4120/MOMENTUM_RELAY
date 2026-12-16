#pragma once
#include "ShaderBase.h"

class MomentumArrowShader final : public ShaderBase
{
public:
    void Init() override;
    void Apply() override;
    void ResetApply() override;
    void Release() override;
    bool IsReady() const;
    void SetParameters(float strength, float elapsedSeconds, float motionCycle, bool isHalo);

private:
    struct Parameters {
        float strength = 0.0f;
        float elapsed = 0.0f;
        float halo = 0.0f;
        float motionCycle = 0.0f;
    };
    static_assert(sizeof(Parameters) == 16);
    Parameters parameters;
    int constantBuffer = -1;
};
