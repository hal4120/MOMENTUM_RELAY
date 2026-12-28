#pragma once
#include "CameraEventBase.h"
#include "../CameraBase.h"
#include <algorithm>
#include <cmath>

// 主人公のモデル座標系で撮影する。街の開始位置に依存しない。
struct KomaWakeShot {
    static constexpr float duration = 13.4f;
    float time = 0;
    MATRIX world = MGetIdent();
    Vector3 bot{};
    bool active = false;
    unsigned long long last = 0;
    int sound = -1;
    static float ease(float t,float a,float b) {
        float u = std::clamp((t-a)/(b-a),0.f,1.f);
        return u*u*(3-2*u);
    }
    Vector3 point(float x,float y,float z) const {
        return Vector3(VTransform(VGet(x,y,z),world));
    }
};

class KomaWakeCameraEvent final : public CameraEventBase {
    const KomaWakeShot& shot;
    Vector3 home;
    Quaternion homeRot;
    float homeFov = 0;
public:
    explicit KomaWakeCameraEvent(const KomaWakeShot& s) : shot(s) {}
    void Start(CameraBase& c) override {
        home=c.GetPos(); homeRot=c.GetRotation(); homeFov=c.GetFov();
        Update(c);
    }
    void Update(CameraBase& c) override {
        const float t=shot.time;
        auto ease=[t](float a,float b){return KomaWakeShot::ease(t,a,b);};
        Vector3 eye, aim=shot.bot;
        float fov=.48f;
        if (t<2.14f) {
            // 掌からゆっくり寄る
            float k=ease(-.6f,2.9f);
            eye=shot.point(.62f-.16f*k,1.51f-.09f*k,-.91f+.07f*k);
            aim=shot.point(.106f,1.335f,-.467f);
            fov=.57f;
        } else if (t<3.83f) {
            // 輪の上端と人差し指
            float k=ease(1.8f,4.1f);
            eye=shot.point(.31f+.13f*k,1.66f,-.94f+.04f*k);
            aim=shot.point(.076f,1.406f,-.456f);
            fov=.455f-.055f*k;
        } else if (t<6.83f) {
            // 点灯。浮上に合わせてティルト
            float k=ease(4.5f,6.8f);
            eye=shot.point(.51f+.48f*k,1.36f+.31f*k,-.716f-.072f*k);
            fov=.46f+.19f*k;
        } else if (t<9.62f) {
            float k=ease(5.9f,10.4f);
            eye=shot.point(.72f-1.05f*k,1.58f+.145f*k,-1.65f);
            aim=shot.point(-.086f-.142f*k,1.56f,-.24f);
            fov=.65f;
        } else {
            // 背中側へ回り込み、通常カメラの位置と画角に戻す
            float k=ease(9.62f,13.36f);
            float angle=-.44f-2.701593f*k;
            float d=1.72f+2.6f*k;
            eye=shot.point(d*std::sin(angle),1.34f+.69f*std::sin(k*DX_PI_F),-d*std::cos(angle));
            aim=shot.point(-.21f*(1-k),1.56f-.61f*k+.163f*std::sin(k*DX_PI_F),-.10f*(1-k));
            fov=.76f+.22f*k;
        }
        const auto v=aim-eye;
        const auto rot=Quaternion::FromEulerXZY(Vector3(-std::atan2(v.y,std::hypot(v.x,v.z)),std::atan2(v.x,v.z),0.0f));
        const float back=ease(11.55f,13.37f);
        c.SetPos(eye+(home-eye)*back);
        c.SetRotation(Quaternion::Slerp(rot,homeRot,back));
        c.SetFov(fov+(homeFov-fov)*back);
    }
    bool IsEnd() const override {return !shot.active;}
    void End(CameraBase& c) override {
        c.SetPos(home); c.SetRotation(homeRot); c.SetFov(homeFov);
    }
};