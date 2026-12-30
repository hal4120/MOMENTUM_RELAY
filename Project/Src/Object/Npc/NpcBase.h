#pragma once
#include "../Common/ActorBase/ActorBase.h"
#include "../Common/Collider/CapsuleCollider.h"
#include <cmath>
#include <algorithm>

#include <vector>

// Residents use foot origins and the NPC_Common_v1 four-weight rig.
// SceneBase owns the actor. GameScene draws it in the daylight and depth passes.
class NpcBase : public ActorBase {
public:
    void Load() override {}
    bool HasModel() const { return model >= 0; }
    void Draw() override {} // DrawResident handles all passes.

    void AddWalkPoint(const Vector3& feet, float degrees) {
        if (!spec.walkFile) return;
        if (route.empty()) {
            wait = spec.firstWait;
            route.push_back({GetTrans().pos,yaw});
            SetColliderMobility(COLLIDER_MOBILITY::Movable);
        }
        route.push_back({feet,(degrees-180.f)*DX_PI_F/180.f});
    }

    void AdvanceWalk(float dt, const Vector3& player) {
        if (walkTrack < 0 || walkDuration <= 0 || dt <= 0) return;
        Vector3 p = GetTrans().pos;
        float distance = 0;
        auto turn = [&](float target) {
            const float delta = std::remainder(target-yaw,2.f*DX_PI_F);
            yaw += std::clamp(delta,-dt*3.5f,dt*3.5f);
            return std::abs(delta)<.35f;
        };
        if (spec.seatFile && (riseTrack<0 || riseDuration<=0 || seatTrack<0 || route.size()<3)) return;
        if (wait > 0) {
            turn(route[current].angle);
            wait -= dt;
        } else if (riseTrack>=0 && (current==0 || (current==1 && direction<0))) {
            const auto delta = route[1].feet-route[0].feet;
            const float facing = std::atan2(delta.x,delta.z)-DX_PI_F;
            // 戻るときは椅子に背を向けてから立ち上がり動作を逆再生する。
            if (direction>0 || rise<1.f || turn(facing)) {
                const auto gap = player-(direction>0 ? route[1].feet : route[0].feet);
                if (std::abs(gap.y)<spec.height && std::hypot(gap.x,gap.z)<spec.radius+60.f &&
                    (rise==0.f || rise==1.f)) return;
                rise = std::clamp(rise+direction*dt/riseDuration,0.f,1.f);
                auto ease = [](float x) {
                    x = std::clamp(x,0.f,1.f);
                    return x*x*(3.f-2.f*x);
                };
                yaw = route[0].angle+std::remainder(facing-route[0].angle,2.f*DX_PI_F)*ease(rise/.31f);
                SetPos(route[0].feet+delta*ease((rise-.31f)/.60f));
                if (rise>=1.f) current=1;
                if (rise<=0.f) {
                    current=0;
                    direction=1;
                    wait=spec.homeWait;
                }
            }
        } else {
            const int next = current+direction;
            const auto delta = route[next].feet-p;
            const float length = delta.Length();
            const auto gap = player-p;
            const bool blocked = std::abs(gap.y)<spec.height &&
                std::hypot(gap.x,gap.z)<spec.radius+80.f &&
                gap.x*delta.x+gap.z*delta.z>0;
            if (length<.01f || (turn(std::atan2(delta.x,delta.z)-DX_PI_F) && !blocked)) {
                const float stride = .96f*spec.height/spec.sourceHeight;
                distance = (std::min)(length,dt*stride*30.f/walkDuration);
                if (distance>=length) {
                    p = route[next].feet;
                    current = next;
                    if (current==0 || current==static_cast<int>(route.size())-1) {
                        direction = -direction;
                        wait = current==0 ? spec.homeWait : spec.stopSeconds;
                    }
                } else p = p+delta*(distance/length);
                walkFrame = std::fmod(walkFrame+distance/stride*walkDuration,walkDuration);
                SetPos(p);
            }
        }
        walkWeight = std::clamp(walkWeight+(distance>0 ? 1.f : -1.f)*dt*6.f,0.f,1.f);
        MV1SetAttachAnimTime(model,walkTrack,1.f+walkFrame);
        if (inspectTrack>=0) {
            const bool arrived = current==static_cast<int>(route.size())-1 && wait>0;
            const float t = arrived ? spec.stopSeconds-wait-1.f : -1.f;
            inspectWeight = std::clamp((std::min)(t,inspectDuration-t)/.24f,0.f,1.f);
            if (inspectWeight>0) MV1SetAttachAnimTime(model,inspectTrack,1.f+t*30.f);
        }

        UpdatePose();
    }

    bool Prepare(const VECTOR& eye, float seconds, float greetingTime) {
        visible = model >= 0 && VSize(VSub(eye,GetTrans().pos.ToVECTOR())) < 6000.f;
        if (visible && track >= 0 && duration > 0)
            MV1SetAttachAnimTime(model,track,1.f + std::fmod(seconds*30.f,duration));
        float weight = 0.f;
        if (greetingTrack >= 0) {
            // The greeting is a one-shot on the event clock. Keep idle advancing
            // underneath it and crossfade only while the arm is near rest.
            const float remaining = greetingDuration - greetingTime;

            if (greetingTime >= 0 && remaining > 0) {
                MV1SetAttachAnimTime(model,greetingTrack,1.f + greetingTime*30.f);
                weight = (std::min)(1.f,(std::min)(greetingTime,remaining)/.16f);
                weight = weight*weight*(3.f-2.f*weight);
            }

            MV1SetAttachAnimBlendRate(model,greetingTrack,weight);
        }
        // 挨拶を優先し、残りの重みを歩行・確認動作・待機に配分する。
        const float remaining = 1.f-weight;
        if (walkTrack>=0) MV1SetAttachAnimBlendRate(model,walkTrack,remaining*walkWeight);
        const float stopped = remaining*(1.f-walkWeight);
        if (inspectTrack>=0) MV1SetAttachAnimBlendRate(model,inspectTrack,stopped*inspectWeight);
        const float idle = stopped*(1.f-inspectWeight);
        if (seatTrack>=0) {
            const float seated = std::clamp(1.f-rise*10.f,0.f,1.f);
            const float standing = std::clamp(rise*10.f-9.f,0.f,1.f);
            if (visible && seatDuration>0)
                MV1SetAttachAnimTime(model,seatTrack,1.f+std::fmod(seconds*30.f,seatDuration));
            MV1SetAttachAnimBlendRate(model,seatTrack,idle*seated);
            if (riseTrack>=0) {
                MV1SetAttachAnimTime(model,riseTrack,1.f+rise*riseDuration*30.f);
                MV1SetAttachAnimBlendRate(model,riseTrack,idle*(1.f-standing-seated));
            }
            if (track>=0) MV1SetAttachAnimBlendRate(model,track,idle*standing);
        } else if (track>=0) MV1SetAttachAnimBlendRate(model,track,idle);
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
        const char* walkFile = nullptr;
        const char* inspectFile = nullptr;
        float firstWait = 9.f, homeWait = 10.f;
        const char* seatFile = nullptr;
        const char* riseFile = nullptr;
        float stopSeconds = 7.f;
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
        if (spec.seatFile && spec.riseFile) {
            seatMotion = MV1LoadModel(spec.seatFile);
            riseMotion = MV1LoadModel(spec.riseFile);
            if (seatMotion>=0) seatTrack = MV1AttachAnim(model,0,seatMotion);
            if (riseMotion>=0) riseTrack = MV1AttachAnim(model,0,riseMotion);
            if (seatTrack>=0) seatDuration = MV1GetAttachAnimTotalTime(model,seatTrack)-1.f;
            if (riseTrack>=0) riseDuration = (MV1GetAttachAnimTotalTime(model,riseTrack)-1.f)/30.f;
        }
        if (!route.empty()) {
            walkMotion = MV1LoadModel(spec.walkFile);
            if (walkMotion>=0) walkTrack = MV1AttachAnim(model,0,walkMotion);
            if (walkTrack>=0) {
                walkDuration = MV1GetAttachAnimTotalTime(model,walkTrack)-1.f;
                MV1SetAttachAnimBlendRate(model,walkTrack,0.f);
            }
        }
        if (walkTrack>=0 && spec.inspectFile) {
            inspectMotion = MV1LoadModel(spec.inspectFile);
            if (inspectMotion>=0) inspectTrack = MV1AttachAnim(model,0,inspectMotion);
            if (inspectTrack>=0) {
                inspectDuration = (MV1GetAttachAnimTotalTime(model,inspectTrack)-1.f)/30.f;
                MV1SetAttachAnimBlendRate(model,inspectTrack,0.f);
            }
        }
        UpdatePose();
    }
    void UpdatePose() {
        const float scale = spec.height/spec.sourceHeight;
        const MATRIX pose = MMult(MGetScale(VGet(scale,scale,scale)),MGetRotY(yaw));
        MV1SetMatrix(model,MMult(pose,MGetTranslate(GetTrans().pos.ToVECTOR())));
    }
    void SubRelease() override {
        if (seatTrack>=0) MV1DetachAnim(model,seatTrack);
        if (riseTrack>=0) MV1DetachAnim(model,riseTrack);
        if (seatMotion>=0) MV1DeleteModel(seatMotion);
        if (riseMotion>=0) MV1DeleteModel(riseMotion);
        seatTrack = riseTrack = seatMotion = riseMotion = -1;
        if (inspectTrack>=0) MV1DetachAnim(model,inspectTrack);
        if (inspectMotion>=0) MV1DeleteModel(inspectMotion);
        inspectTrack = inspectMotion = -1;
        if (walkTrack>=0) MV1DetachAnim(model,walkTrack);
        if (walkMotion>=0) MV1DeleteModel(walkMotion);
        walkTrack = walkMotion = -1;
        if (greetingTrack >= 0) MV1DetachAnim(model,greetingTrack);
        if (greetingMotion >= 0) MV1DeleteModel(greetingMotion);
        greetingTrack = greetingMotion = -1;
        if (track >= 0) MV1DetachAnim(model,track);
        if (model >= 0) MV1DeleteModel(model);
        track = model = -1;
    }

private:
    struct Stop { Vector3 feet; float angle; };
    std::vector<Stop> route;
    int current = 0, direction = 1, walkMotion = -1, walkTrack = -1;
    int seatTrack = -1, riseTrack = -1, seatMotion = -1, riseMotion = -1;
    float seatDuration = 0, riseDuration = 0, rise = 0;
    int inspectMotion = -1, inspectTrack = -1;
    float inspectDuration = 0, inspectWeight = 0;
    float wait = 0, walkFrame = 0, walkDuration = 0, walkWeight = 0;
    Profile spec;
    float yaw, duration = 0;
    int model = -1, track = -1;
    int greetingMotion = -1, greetingTrack = -1;
    float greetingDuration = 0;
    bool visible = false;
};
