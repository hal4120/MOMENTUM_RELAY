#pragma once
#include "KomaWakeCameraEvent.h"

struct MorningGreeting {
    static constexpr float duration = 14.6f;
    float time = 0;
    unsigned long long last = 0;
    Vector3 hero{}, shop{};
    bool active = false;
};

class GreetingCameraEvent final : public CameraEventBase {
    const MorningGreeting& shot;
    Vector3 home;
    Quaternion rotation;
    float fov = 0;
public:
    explicit GreetingCameraEvent(const MorningGreeting& s) : shot(s) {}
    void Start(CameraBase& c) override {
        home=c.GetPos(); rotation=c.GetRotation(); fov=c.GetFov();
        Update(c);
    }
    void Update(CameraBase& c) override {
        const float t=shot.time;
        auto forward=shot.shop-shot.hero;
        forward.y=0;
        forward=forward.Normalized();
        const Vector3 side(forward.z,0.f,-forward.x);
        Vector3 eye,aim;
        float lens;
        if (t<6.1f || t>=11.65f) {
            // Look past the mechanic's shoulder, keeping the fruit display in frame.
            const float k=KomaWakeShot::ease(t,0,6.1f);
            eye=shot.hero-forward*(235.f-30.f*k)+side*98.f+Vector3::Yonly(80);
            aim=shot.shop+Vector3::Yonly(124)-side*34.f;
            lens=.57f-.08f*k;
        } else {
            // Reverse angle on the pair, on the same side of the action line.
            eye=shot.hero+forward*245.f+side*108.f+Vector3::Yonly(64);
            aim=shot.hero+Vector3::Yonly(45)-side*16.f;
            lens=.52f;
        }
        const auto v=aim-eye;
        const auto rot=Quaternion::FromEulerXZY(Vector3(-std::atan2(v.y,std::hypot(v.x,v.z)),std::atan2(v.x,v.z),0.f));
        const float back=KomaWakeShot::ease(t,13.65f,14.58f);
        // Cut to the bridge before settling into the normal follow camera.
        if (t>=13.65f) {
            c.SetPos(home+Vector3::Yonly(32*(1-back)));
            c.SetRotation(rotation);
            c.SetFov(fov-.09f*(1-back));
        } else {
            c.SetPos(eye); c.SetRotation(rot); c.SetFov(lens);
        }
    }
    bool IsEnd() const override { return !shot.active; }
    void End(CameraBase& c) override {
        c.SetPos(home); c.SetRotation(rotation); c.SetFov(fov);
    }
};
