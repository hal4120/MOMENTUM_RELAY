#include "MomentumIndicator.h"
#include "../Player.h"
#include "../../../Common/WorkshopHud.h"
#include "../../../Application/Application.h"
#include <cstdio>

#include "../../../Manager/Camera/CurrentCamera.h"

MomentumIndicator::MomentumIndicator(const Vector3& stealVelocity, const Vector3& nextMarker, const bool& showNextMarker) :
    ActorBase(),
    tempScreenHandle(-1),
    uiCamera(FixedPointCamera::LookAt, Vector3(0.0f, 0.0f, -UI_CAMERA_DISTANCE), Vector3()),
    nextMarker(nextMarker), showNextMarker(showNextMarker),
    stealVelocity(stealVelocity)
{
    SetDrawType(DefaultDrawType());
}

void MomentumIndicator::Load(void)
{
    tempScreenHandle = MakeScreen(TEMP_SCREEN_SIZE.x, TEMP_SCREEN_SIZE.y, TRUE);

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
    if (Player::isFirstCameraEvent) return;
    // 現在の対象にはリムライトと矢印、次の候補には小さな水色の菱形を表示する。
    if (showNextMarker) {
        const VECTOR screen = ConvWorldPosToScreenPos(nextMarker.ToVECTOR());
        if (screen.z > 0.0f && screen.z < 1.0f) {
            const int x = static_cast<int>(screen.x), y = static_cast<int>(screen.y);
            const int dx[] = {0, 8, 0, -8, 0};
            const int dy[] = {-10, 0, 10, 0, -10};
            for (int width : {4, 2}) {
                const auto color = width == 4 ? GetColor(16, 54, 74) : GetColor(112, 244, 255);
                for (int i = 0; i < 4; ++i)
                    DrawLine(x + dx[i], y + dy[i], x + dx[i+1], y + dy[i+1], color, width);
            }
        }
    }
    using namespace WorkshopHud;
    WorkshopHud::Paint paint;
    const int left=26, bottom=App::SCREEN_SIZE_Y-25;
    const float speed=stealVelocity.Length();
    if (speed < .001f || tempScreenHandle < 0) {
        const int x=left+26,y=bottom-26;
        face(left,bottom-52,174,52,25);
        disc(x,y,17,teal);
        DrawCircleAA(float(x),float(y),12,32,muted,FALSE,1.5f);
        DrawLineAA(float(x-6),float(y+6),float(x+6),float(y-6),muted,3);
        label(x+28,y-10,"勢い",paper);
        center(x+108,y-8,"空",muted,FontKinds::HudSmall);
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

    const int x=left+68,y=bottom-68;
    face(x,y-49,212,98);
    const char* depth = direction.z>.45f ? "奥へ" : direction.z<-.45f ? "手前へ" :
        direction.y>.75f ? "上へ" : direction.y<-.75f ? "下へ" : direction.x>0 ? "右へ" : "左へ";
    label(x+79,y-35,"勢い保持中",gold,FontKinds::HudSmall);
    label(x+159,y-35,depth,mint,FontKinds::HudSmall);
    char number[24];
    std::snprintf(number,sizeof(number),"%.1f",speed*.4f);
    label(x+78,y-15,number,paper,FontKinds::HudNumber);
    label(x+84+width(number,FontKinds::HudNumber),y-2,"m/s",muted,FontKinds::HudSmall);
    // 150単位が1m、毎秒60フレーム。目盛りは一つ0.6m/s。
    for(int i=0;i<12;++i)
        rect(x+79+10*i,y+24,8,7,2,i*1.5f<speed ? (i<9 ? mint : gold) : 0x36555b);
    disc(x,y,68,deep); disc(x,y,66,brass); disc(x,y,64,gold);
    disc(x,y,61,ink); disc(x,y,50,0x164852);
    for(int i=0;i<32;++i){
        const float a=i*.19634954f,u=std::cos(a),v=std::sin(a),r=i%4==0 ? 50.f : 54.f;
        DrawLineAA(x+r*u,y+r*v,x+58*u,y+58*v,i%4==0 ? gold : muted,i%4==0 ? 3.f : 1.f);
    }
    SetDrawBlendMode(DX_BLENDMODE_PMA_ALPHA,255);
    DrawExtendGraph(x-71,y-71,x+71,y+71,tempScreenHandle,TRUE);
}

void MomentumIndicator::Release(void)
{
    arrowEffect.Release();
    if (tempScreenHandle >= 0) { DeleteGraph(tempScreenHandle); tempScreenHandle = -1; }
    uiCamera.Release();
}
