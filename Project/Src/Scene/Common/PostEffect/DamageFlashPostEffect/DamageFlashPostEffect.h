#pragma once
#include "../PostEffectBase.h"

struct DamageFlashParameters
{
    float intensity, edgeStrength, padding[2];
};
static_assert(sizeof(DamageFlashParameters) == 16);

// 被ダメージ時の閃光
class DamageFlashPostEffect : public ParameterPostEffect<DamageFlashParameters>
{
public:
    DamageFlashPostEffect(float intensity, float edgeStrength, float duration = 60.0f);
    void Update() override;
    bool IsFinished() const override { return elapsedTime >= duration; }

private:
    // 既存の呼び出しに合わせ、寿命はゲーム内のフレーム数で指定する。
    float initialIntensity;
    float duration;
    float elapsedTime = 0.0f;
};
