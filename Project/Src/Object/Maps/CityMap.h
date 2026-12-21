#pragma once
#include <string>
#include <unordered_map>
#include <vector>
#include "../../Object/Common/Transform/Transform.h"
#include "../Pendulum/PendulumDefinition.h"

// Map renderer. Model handles are shared and owned by this class.
class CityMap {
public:
    CityMap() = default;

    bool Load(const std::string& jsonPath, const std::string& assetRoot);
    bool ValidateLoadedModels() const;
    void Draw(int selectedGroup = -1) const;
    void AdvanceMotion(float frames);
    size_t DriveCount() const { return drives.size(); }
    bool HasActor(size_t i) const { return drives[i].kind != "Cable"; }
    bool LoadDrives(const std::string& path);
    void Animate(double seconds);
    struct Platform {
        size_t drive;
        Vector3 center, size;
    };
    const std::vector<Platform>& Platforms() const { return platforms; }
    Vector3 PlatformOffset(size_t drive) const { return drives[drive].offset * 150.0f; }
    void Release();
    size_t GetObjectCount() const { return objects.size(); }
    size_t GetModelCount() const { return models.size(); }

    const std::vector<PendulumDefinition>& GetPendulums() const { return pendulums; }

    struct BoxCollision {
        Vector3 center;
        Vector3 size;
        Quaternion rotation;
    };
    const std::vector<BoxCollision>& GetBoxCollisions() const { return boxCollisions; }
    struct MeshCollision {
        std::vector<Vector3> vertices; // game world coordinates
        std::vector<unsigned int> indices;
    };
    const std::vector<MeshCollision>& GetMeshCollisions() const { return meshCollisions; }

private:
    friend class CanalActor;
    struct Clock {
        double seconds = 0;
        bool frozen = false, selected = false;
        float rate = 1;
    };
    std::vector<Clock> clocks;
    struct Drive {
        int group = -1;
        Vector3 center, size, velocity, omega;
        float radius = 0;
        std::vector<Vector3> path;
        std::vector<float> distances;
        std::string kind;
        int parent;
        Vector3 pivot, axis, end, offset;
        float amount, period, phase;
        Quaternion rotation;
    };
    std::vector<Drive> drives;
    std::vector<Platform> platforms;
    struct Binding {
        size_t model;
        int drive;
        Vector3 pos, scale;
        Quaternion rotation;
    };
    std::vector<Binding> bindings;
    struct Instance {
        std::string meshName;
        int handle = -1;
        int group = -1;
        Transform transform;
    };
    std::unordered_map<std::string, int> models;
    std::vector<Instance> objects;
    std::vector<BoxCollision> boxCollisions;
    std::vector<MeshCollision> meshCollisions;
    std::vector<PendulumDefinition> pendulums;
};
