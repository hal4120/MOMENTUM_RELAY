#pragma once
#include "../Common/MomentumActorBase/MomentumActorBase.h"

class CityMap;

// One target per moving part. Linked parts share the assembly clock in CityMap.
class CanalActor final : public MomentumActorBase {
public:
    CanalActor(CityMap& map, size_t index) : map(map), index(index) {}
    size_t DriveIndex() const { return index; }
    void Load() override;
    Vector3 VelSteal() override;
    bool CanTakeMomentum() const override;
    void OnSelfBoost() override;
    float UpwardBoostLimit() const override;
    bool InspectionTarget(const Vector3& position) const override;
    bool CanReceiveMomentum() const override;
    void VelGive(const Vector3& velocity) override;
    void OnTargeted() override;
    void OnUntargeted() override;
    MomentumIndicatorPlacement GetMomentumIndicatorPlacement() const override;

private:
    void SubUpdate() override;
    void SubDraw() override;
    CityMap& map;
    size_t index;
    Vector3 center, sample, nominal;
    float radius = 0;
    bool targeted = false;
};
