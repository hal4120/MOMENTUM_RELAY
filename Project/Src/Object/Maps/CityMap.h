#pragma once
#include <string>
#include <unordered_map>
#include <vector>
#include "../../Object/Common/Transform/Transform.h"
#include "../Pendulum/PendulumDefinition.h"

// Static map renderer. Model handles are shared and owned by this class.
class CityMap {
public:
    CityMap() = default;

    bool Load(const std::string& jsonPath, const std::string& assetRoot);
    bool ValidateLoadedModels() const;
    void Draw() const;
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
    struct Instance {
        std::string meshName;
        int handle = -1;
        Transform transform;
    };
    std::unordered_map<std::string, int> models;
    std::vector<Instance> objects;
    std::vector<BoxCollision> boxCollisions;
    std::vector<MeshCollision> meshCollisions;
    std::vector<PendulumDefinition> pendulums;
};
