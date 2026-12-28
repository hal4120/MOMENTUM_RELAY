#pragma once

#include "../../../Common/Vector2I.h"
#include "../../Common/ActorBase/ActorBase.h"
#include "../../Common/Effect/MomentumArrowEffect.h"
#include "../../../Manager/Camera/FixedPoint/FixedPointCamera.h"

class MomentumIndicator : public ActorBase
{
public:
    explicit MomentumIndicator(const Vector3& stealVelocity, const Vector3& nextMarker, const bool& showNextMarker);
    ~MomentumIndicator() override = default;

    void Load(void) override;
    void Update(void) override;
    void Draw(void) override;
    void Release(void) override;

private:
    void SubInit(void) override;
    MomentumArrowEffect arrowEffect;

    // デフォルト描画タイプ設定
    ACTOR_DRAW_TYPE DefaultDrawType(void)const override { return ACTOR_DRAW_TYPE::Ui; }

    const Vector2I TEMP_SCREEN_SIZE = Vector2I(200, 200);
    static constexpr float ARROW_LENGTH = 108.0f;
    static constexpr float UI_CAMERA_DISTANCE = 200.0f;

    int tempScreenHandle;
    FixedPointCamera uiCamera;
    const Vector3& nextMarker;
    const bool& showNextMarker;
    const Vector3& stealVelocity;
};
