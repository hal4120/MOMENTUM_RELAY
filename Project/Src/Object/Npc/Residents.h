#pragma once
#include "NpcBase.h"
#include <string>

class Grocer final : public NpcBase {
public:
    Grocer(const Vector3& feet, float yaw)
        : NpcBase({"Data/Model/Residents/Grocer.mv1",1.833f,190.f,34.f,"Data/Model/Residents/GrocerWave.mv1"},feet,yaw) {}
};

// Register each Unity NPC_<type> here. Multiple placements can share a type.
inline NpcBase* CreateResident(const std::string& type, const Vector3& feet, float yaw) {
    if (type == "Grocer") return new Grocer(feet,yaw);
    return nullptr;
}
