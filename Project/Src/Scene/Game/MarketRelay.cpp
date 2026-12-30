#include "GameScene.h"
#include "../ActorUseDefine.h"
#include "../../Application/Application.h"
#include "../../Object/Maps/CityMap.h"
#include "../../Object/Player/Player.h"
#include "../../Manager/Camera/FollowRemote/FollowRemoteCamera.h"
#include "../../Manager/Font/FontManager.h"
#include <cmath>
#include <cstdio>
#include <algorithm>

void GameScene::UpdateRelay()
{
    const auto& gates = map->RelayGates();
    if (gates.empty()) return;
    const int finish = static_cast<int>(gates.size())-1;
    auto gatePosition = [&](int i) { return gates[i].position; };
    const bool start = false; // 展示版ではタイムアタックの受付を停止
    const bool exit = CheckHitKey(KEY_INPUT_F11) != 0;
    const bool retry = start && !relayStartKey;
    const bool leave = exit && !relayExitKey;
    relayStartKey = start;
    relayExitKey = exit;
    if (Player::isFirstCameraEvent) return;

    auto* player = ActorSerch<Player>(actors);
    if (retry || (leave && relayGate >= 0)) {
        relayGate = retry ? 0 : -1;
        relayTime = 0;
        const auto forward = gatePosition(1)-gatePosition(0);
        const float yaw = retry ? std::atan2(forward.x,forward.z) :
            (map->WorkshopStart(playerStart) ? -DX_PI_F*.5f : 0.f);
        player->ResetRelay(retry ? gatePosition(0) : playerStart, yaw);
        if (retry) map->ResetMarketDrives();
        static_cast<FollowRemoteCamera*>(camera)->SnapBehind(yaw);
        return;
    }
    if (relayGate < 0) return;
    const Vector3 pos = player->GetTrans().pos;
    float surface=0;
    if (pos.y < -120.0f && !map->RiverSurface(pos,surface)) {
        // 川底が通常の落下復帰ラインより高いため、試走中は水面で判定する。
        const int previous = (std::max)(0,relayGate-1);
        const Vector3 direction = gatePosition((std::min)(finish,previous+1))-gatePosition(previous);
        const float yaw = previous==finish ? DX_PI_F : std::atan2(direction.x,direction.z);
        player->ResetRelay(gatePosition(previous)+Vector3::Yonly(160),yaw,false);
        static_cast<FollowRemoteCamera*>(camera)->SnapBehind(yaw);
        return;
    }
    if (relayGate > finish) return;
    if (relayGate == 0) {
        if ((pos-gatePosition(0)).LengthSq() < 75*75) return;
        relayGate = 1;
        relayStart = GetTickCount64();
    }
    // 集中モード中も実時間で計測する。
    relayTime = GetTickCount64() - relayStart;
    const Vector3 delta = gatePosition(relayGate) - pos;
    if (pos.y < -30 || delta.x*delta.x + delta.z*delta.z > 300*300) return;
    if (++relayGate > finish) {
        if (!relayBest || relayTime < relayBest) relayBest = relayTime;
        // 桟橋の先は海なので、ゴール時だけ水平の勢いを止めて結果を読めるようにする。
        auto* body = player->GetPhysicsBody();
        body->SetVelocity(Vector3::Yonly((std::min)(body->GetVelocity().y,0.0f)));
    }
}

void GameScene::SubAlphaDraw()
{
    if (auto* player = ActorSerch<Player>(actors)) player->DrawMomentumEffects();
    if (!daylight) return;
    const auto& gates = map->RelayGates();
    if (gates.empty()) return;
    const int finish = static_cast<int>(gates.size())-1;
    auto gatePosition = [&](int i) { return gates[i].position; };
    SetUseLighting(FALSE);
    SetWriteZBuffer3D(false);
    map->DrawJets();
    SetWriteZBuffer3D(true);
    SetUseLighting(TRUE);
    if (relayGate < 0 || relayGate > finish) return;
    // 路面の矢印と次の通過地点。壁の裏の目印は深度テストで隠す。
    SetUseLighting(FALSE);
    const int next = (std::max)(1, relayGate);
    const unsigned int gold = GetColor(255,202,67), blue = GetColor(73,237,255);
    SetWriteZBuffer3D(false);
    for (int i=next; i<=finish && i<=next+1; ++i) {
        Vector3 a=gatePosition(i-1), b=gatePosition(i);
        a.y-=79; b.y-=79;
        const Vector3 dir=(b-a).Normalized(), side=Vector3::Yonly(1).Cross(dir);
        const auto color=i==next ? gold : blue;
        for (float t=110; t<(b-a).Length(); t+=200) {
            const auto tip=a+dir*t;
            for (float sign : {-1.0f,1.0f}) {
                const auto tail=tip-dir*36+side*(sign*35);
                DrawCapsule3D(tip.ToVECTOR(),tail.ToVECTOR(),3,5,color,color,TRUE);
            }
        }
        for (float sign : {-1.0f,1.0f}) {
            const auto foot=b+side*(sign*200);
            DrawCapsule3D(foot.ToVECTOR(),(foot+Vector3::Yonly(240)).ToVECTOR(),3,5,color,color,TRUE);
        }
    }
    SetWriteZBuffer3D(true);
    SetUseLighting(TRUE);
}

void GameScene::DrawRelay()
{
    const auto& gates = map->RelayGates();
    if (gates.empty()) return;
    const int finish = static_cast<int>(gates.size())-1;
    auto gatePosition = [&](int i) { return gates[i].position; };
    if (Player::isFirstCameraEvent) return;
    const int font=Font::GetIns().GetFont(FontKinds::Default20);
    const auto gold=GetColor(255,213,96), white=GetColor(245,252,255);
    auto line=[&](int x,int y,const char* text,unsigned int color) {
        DrawStringToHandle(x+2,y+2,text,GetColor(15,28,37),font);
        DrawStringToHandle(x,y,text,color,font);
    };
    if (relayGate<0) {

        return;
    }
    const auto* player=ActorSerch<Player>(actors);
    // 目標が建物に隠れたときにも進む方向を見失わないようにする。
    if (relayGate<=finish) {
        const auto goal = gatePosition((std::max)(relayGate,1)) + Vector3::Yonly(80);
        const auto p = ConvWorldPosToScreenPos(goal.ToVECTOR());
        if (p.z>0 && p.z<1 && p.x>14 && p.x<App::SCREEN_SIZE_X-14 && p.y>158 && p.y<App::SCREEN_SIZE_Y-24) {
            const int px=static_cast<int>(p.x), py=static_cast<int>(p.y);
            for(int w : {8,4}) {
                const auto color=w==8 ? GetColor(46,39,17) : gold;
                for (int side : {-1,1}) {
                    DrawLine(px,py,px+side*12,py-9,color,w);
                    DrawLine(px,py+10,px+side*12,py+1,color,w);
                }
            }
        }
    }
    const int x=App::SCREEN_SIZE_X/2-230;
    char text[160];
    const bool done = relayGate>finish;
    SetDrawBlendMode(DX_BLENDMODE_ALPHA,190);
    DrawBox(x-14,68,x+474,155,GetColor(14,39,55),TRUE);
    SetDrawBlendMode(DX_BLENDMODE_NOBLEND,0);
    if (done) {
        std::snprintf(text,sizeof(text),"港に到着！   %.2f 秒    ベスト %.2f 秒",relayTime*.001,relayBest*.001);
    } else if (!relayGate) {
        std::snprintf(text,sizeof(text),"市場 → 港   移動で開始   右クリックで加速");
    } else {
        const Vector3 offset=gatePosition(relayGate)-player->GetTrans().pos;
        std::snprintf(text,sizeof(text),"%02d / %02d   %s   %.1f m      %.2f 秒",relayGate,finish,
            gates[relayGate].label.c_str(),std::hypot(offset.x,offset.z)/150,relayTime*.001);
        // 画面外の目的地もカメラ基準の方位で示す。
        const auto local=camera->GetRotation().Inversed().Rotate(Vector3(offset.x,0.0f,offset.z));
        const float angle=std::atan2(local.x,local.z);
        const int cx=x+448,cy=110;
        auto point=[&](float a,int r){return std::pair<int,int>{cx+int(r*sinf(a)),cy-int(r*cosf(a))};};
        auto [ax,ay]=point(angle,18);
        auto [bx,by]=point(angle+2.4f,12);
        auto [cx2,cy2]=point(angle-2.4f,12);
        DrawTriangle(ax,ay,bx,by,cx2,cy2,gold,TRUE);
    }
    line(x,74,text,gold);
    const auto v=player->GetPhysicsBody()->GetVelocity();
    std::snprintf(text,sizeof(text),"速度 %4.1f km/h     自己付与 %u 回",std::hypot(v.x,v.z)*1.44,player->RelayUses());
    line(x,100,text,white);
    if (!done && gates[relayGate].jump)
        line(x+266,100,"ジャンプで越える",gold);

}
