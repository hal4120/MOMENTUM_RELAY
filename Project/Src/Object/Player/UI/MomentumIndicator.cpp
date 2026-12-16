#include "MomentumIndicator.h"

#include "../../../Manager/Camera/CurrentCamera.h"

MomentumIndicator::MomentumIndicator(const Vector3& stealVelocity) :
    ActorBase(),
    tempScreenHandle(-1),
    frameHandle(-1),
    uiCamera(FixedPointCamera::LookAt, Vector3(0.0f, 0.0f, -UI_CAMERA_DISTANCE), Vector3()),
    stealVelocity(stealVelocity)
{
    SetDrawType(DefaultDrawType());
}

void MomentumIndicator::Load(void)
{
    tempScreenHandle = MakeScreen(TEMP_SCREEN_SIZE.x, TEMP_SCREEN_SIZE.y, TRUE);
    frameHandle = LoadGraph("Data/Image/Game/UI/MomentumIndicatorFrame.png");
}

void MomentumIndicator::SubInit(void)
{
    arrowEffect.Init();
    arrowEffect.Restart();
}

void MomentumIndicator::Update(void)
{
    arrowEffect.Update();
}

void MomentumIndicator::Draw(void)
{
    if (frameHandle < 0) { return; }

    // Draw the frame first: its pale center is opaque and would hide the arrow.
    if (tempScreenHandle < 0 ||
        stealVelocity.LengthSq() <= 0.000001f) {
        DrawGraph(UI_X, UI_Y, frameHandle, TRUE);
        return;
    }

    const int previousScreen = GetDrawScreen();
    SetDrawScreen(tempScreenHandle);
    ClearDrawScreen();

    // Apply the independent UI camera; do not replace CurrentCamera's pointer.
    uiCamera.Apply();
    SetCameraNearFar(1.0f, 1000.0f);
    const Vector3 direction = CurrentCamera::Get().GetRotation().Inversed().Rotate(stealVelocity.Normalized());
    arrowEffect.DrawArrow(direction * (-ARROW_LENGTH * 0.5f), direction, ARROW_LENGTH, stealVelocity.Length());

    SetDrawScreen(previousScreen);
    CurrentCamera::Get().Apply();

    // Composite the 200x200 UI in the same coordinates.
    DrawGraph(UI_X, UI_Y, frameHandle, TRUE);
    int blendMode, blendParameter;
    GetDrawBlendMode(&blendMode, &blendParameter);
    SetDrawBlendMode(DX_BLENDMODE_PMA_ALPHA, 255);
    DrawGraph(UI_X, UI_Y + 15, tempScreenHandle, TRUE);
    SetDrawBlendMode(blendMode, blendParameter);
}

void MomentumIndicator::Release(void)
{
    arrowEffect.Release();
    if (frameHandle >= 0) { DeleteGraph(frameHandle); frameHandle = -1; }
    if (tempScreenHandle >= 0) { DeleteGraph(tempScreenHandle); tempScreenHandle = -1; }
    uiCamera.Release();
}
