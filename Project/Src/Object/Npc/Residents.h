#pragma once
#include "NpcBase.h"
#include <string>

class Grocer final : public NpcBase {
public:
    Grocer(const Vector3& feet, float yaw)
        : NpcBase({"Data/Model/Residents/Grocer.mv1",1.833f,190.f,34.f,"Data/Model/Residents/GrocerWave.mv1",
            "Data/Model/Residents/GrocerWalk.mv1","Data/Model/Residents/GrocerInspect.mv1",16.f,24.f},feet,yaw) {}
};

class Marlow final : public NpcBase {
public:
    Marlow(const Vector3& feet, float yaw)
        : NpcBase({"Data/Model/Residents/Marlow.mv1",1.904f,198.f,36.f},feet,yaw) {}
};

class MarlowSeated final : public NpcBase {
public:
    MarlowSeated(const Vector3& feet, float yaw)
        : NpcBase({"Data/Model/Residents/MarlowSeated.mv1",1.636f,170.1f,28.f},feet,yaw) {}
};

class MarlowMarket final : public NpcBase {
public:
    MarlowMarket(const Vector3& feet, float yaw)
        : NpcBase({"Data/Model/Residents/Marlow.mv1",1.904f,198.f,28.f,nullptr,
            "Data/Model/Residents/MarlowWalk.mv1","Data/Model/Residents/MarlowMarket.mv1",12.f,22.f,
            "Data/Model/Residents/MarlowSeated.mv1","Data/Model/Residents/MarlowRise.mv1",17.f},feet,yaw) {}
};

class Avery final : public NpcBase {
public:
    Avery(const Vector3& feet, float yaw)
        : NpcBase({"Data/Model/Residents/Avery.mv1",1.903f,187.f,33.f,nullptr,"Data/Model/Residents/AveryWalk.mv1"},feet,yaw) {}
};

// Register each Unity NPC_<type> here. Multiple placements can share a type.
inline NpcBase* CreateResident(const std::string& type, const Vector3& feet, float yaw) {
    if (type == "Grocer") return new Grocer(feet,yaw);
    if (type == "Marlow") return new Marlow(feet,yaw);
    if (type == "MarlowSeated") return new MarlowSeated(feet,yaw);
    if (type == "MarlowMarket") return new MarlowMarket(feet,yaw);
    if (type == "Avery") return new Avery(feet,yaw);
    return nullptr;
}
