#pragma once
#include "../Common/ActorBase/ActorBase.h"
#include "../Common/Collider/CapsuleCollider.h"
#include <cmath>
#include <algorithm>

// Stationary residents use foot origins and the NPC_Common_v1 four-weight rig.
// SceneBase owns the actor. GameScene draws it in the daylight and depth passes.
class NpcBase : public ActorBase {
public:
    void Load() override {}
    bool HasModel() const { return model >= 0; }
    void Draw() override {} // DrawResident handles all passes.

    bool Prepare(const VECTOR& eye, float seconds, float greetingTime) {
        visible = model >= 0 && VSize(VSub(eye,GetTrans().pos.ToVECTOR())) < 6000.f;
        if (visible && track >= 0 && duration > 0)
            MV1SetAttachAnimTime(model,track,1.f + std::fmod(seconds*30.f,duration));
        if (greetingTrack >= 0) {
            // The greeting is a one-shot on the event clock. Keep idle advancing
            // underneath it and crossfade only while the arm is near rest.
            const float remaining = greetingDuration - greetingTime;
            float weight = 0.f;
            if (greetingTime >= 0 && remaining > 0) {
                MV1SetAttachAnimTime(model,greetingTrack,1.f + greetingTime*30.f);
                weight = (std::min)(1.f,(std::min)(greetingTime,remaining)/.16f);
                weight = weight*weight*(3.f-2.f*weight);
            }
            if (track >= 0) MV1SetAttachAnimBlendRate(model,track,1.f-weight);
            MV1SetAttachAnimBlendRate(model,greetingTrack,weight);
        }
        return visible;
    }
    void DrawResident() const {
        if (visible) MV1DrawModel(model);
    }

protected:
    struct Profile {
        const char* file;
        float sourceHeight, height, radius;
        const char* greetingFile = nullptr;
    };
    NpcBase(Profile profile, const Vector3& feet, float yawDegrees)
        : spec(profile), yaw((yawDegrees-180.f)*DX_PI_F/180.f) {
        SetColliderMobility(COLLIDER_MOBILITY::Static);
        SetPos(feet);
        const float half = spec.height*.5f;
        const auto axis = Vector3::Yonly(half-spec.radius);
        AddCollider(new CapsuleCollider(COLLIDER_TAG::Stage,axis,axis*(-1.f),
            spec.radius,Vector3::Yonly(half)));
    }
    void SubInit() override {
        model = MV1LoadModel(spec.file);
        if (model < 0) {
            for (auto* c : GetColliders()) c->SetJudgeFlg(false);
            return;
        }
        if (MV1GetAnimNum(model)>0) track = MV1AttachAnim(model,0);
        if (track >= 0) duration = MV1GetAttachAnimTotalTime(model,track)-1.f;
        if (spec.greetingFile) {
            greetingMotion = MV1LoadModel(spec.greetingFile);
            if (greetingMotion >= 0) greetingTrack = MV1AttachAnim(model,0,greetingMotion);
            if (greetingTrack >= 0) {
                greetingDuration = (MV1GetAttachAnimTotalTime(model,greetingTrack)-1.f)/30.f;
                MV1SetAttachAnimBlendRate(model,greetingTrack,0.f);
            }
        }
        const float scale = spec.height/spec.sourceHeight;
        const MATRIX pose = MMult(MGetScale(VGet(scale,scale,scale)),MGetRotY(yaw));
        MV1SetMatrix(model,MMult(pose,MGetTranslate(GetTrans().pos.ToVECTOR())));
    }
    void SubRelease() override {
        if (greetingTrack >= 0) MV1DetachAnim(model,greetingTrack);
        if (greetingMotion >= 0) MV1DeleteModel(greetingMotion);
        greetingTrack = greetingMotion = -1;
        if (track >= 0) MV1DetachAnim(model,track);
        if (model >= 0) MV1DeleteModel(model);
        track = model = -1;
    }

private:
    Profile spec;
    float yaw, duration = 0;
    int model = -1, track = -1;
    int greetingMotion = -1, greetingTrack = -1;
    float greetingDuration = 0;
    bool visible = false;
};
