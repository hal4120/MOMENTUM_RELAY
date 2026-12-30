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
    bool ValidateLoadedModels();
    enum class Pass { Legacy, SunDepth, StaticSunDepth, CameraDepth, Daylight, DryCity, Water };
    void Draw(int selectedGroup = -1, Pass pass = Pass::Legacy, const int* normals = nullptr) const;
    static constexpr int StoneTypes = 4;
    bool RiverSurface(const Vector3& point, float& height) const;
    int StoneTexture(int type) const;
    struct RelayGate {
        Vector3 position;
        bool jump;
        std::string label;
    };
    void LoadTutorialRoute(const std::string& path);
    enum class Commute { Take, Carry, Give, Opening, Cross, Lift, Launch, Land, Done };
    Commute GuideCommute(const Vector3& p, Vector3& target) const;
    bool HasCommute() const { return shuttle >= 0; }
    bool UpdateCommute(const Vector3& p, bool grounded, Vector3& recovery);
    void LoadMarketRelay(const std::string& path);
    const std::vector<RelayGate>& RelayGates() const { return relayGates; }
    void ResetMarketDrives();
    bool WorkshopStart(Vector3& position) const;
    Vector3 WorkshopEntry() const;
    Vector3 BridgeCargo() const { return bridgeCargo; }
    struct WalkPoint { Vector3 feet; float yaw; };
    struct Resident { std::string type; Vector3 feet; float yaw; std::vector<WalkPoint> route; };
    const std::vector<Resident>& Residents() const { return residents; }
    bool HasApproach() const { return hasApproach; }
    bool WorkshopHint(const Vector3& player, bool holding) const;
    bool WorkshopOpen() const;
    enum class WheelJob { Waiting, Fault, Cleared, Done };
    WheelJob WheelStatus() const { return wheelJob; }
    bool WheelStopped() const;
    bool OnInspectionDeck(const Vector3& p) const;
    void InspectWheel(const Vector3& p);
    Vector3 WheelFaultPoint() const;
    double WheelTurns() const;
    float WheelDistance(const Vector3& position) const;
    bool AtWorkbench(const Vector3& position) const;
    void DrawJets() const;
    void AdvanceMotion(float frames);
    size_t DriveCount() const { return drives.size(); }
    bool HasActor(size_t i) const { return !drives[i].visualOnly && drives[i].kind != "Cable"; }
    bool LoadDrives(const std::string& path);
    void Animate(double seconds);
    struct Platform {
        size_t drive;
        Vector3 center, size;
        bool floating = false;
        Quaternion orientation;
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
        std::string hierarchyPath;
        std::vector<Vector3> vertices; // game world coordinates
        std::vector<unsigned int> indices;
    };
    const std::vector<MeshCollision>& GetMeshCollisions() const { return meshCollisions; }

private:
    struct WaterPlane { MATRIX inverse; VECTOR lo, hi; float height; };
    std::vector<WaterPlane> rivers;
    std::string modelRoot;
    int LoadSharedModel(const std::string& path);
    friend class CanalActor;
    friend class GameScene;
    bool BindWorkshop();
    int shutterDrive = -1, workshopFan = -1, workshopControl = -1;
    std::vector<Resident> residents;
    bool hasApproach = false;
    Vector3 approachStart, bridgeCargo;
    int shuttle = -1, cart = -1, bridge = -1, hoist = -1, shortcut = -1;
    float cartSpeed = 0;
    bool launched = false, arrived = false;
    Vector3 landing, landingSize;
    struct RouteRope { size_t model; Vector3 top, end; };
    std::vector<RouteRope> routeRopes;
    std::vector<BoxCollision> bridgeRails;
    int upperWheel = -1;
    WheelJob wheelJob = WheelJob::Waiting;
    Vector3 landingMin, landingMax;
    bool hasLanding = false;
    Vector3 benchCenter, benchFront;
    struct Clock {
        double seconds = 0;
        bool frozen = false, selected = false;
        float rate = 1;
    };
    std::vector<Clock> clocks;
    size_t firstRelayClock = 0;
    std::vector<RelayGate> relayGates;
    struct Drive {
        Quaternion colliderRotation;
        int group = -1;
        Vector3 center, size, velocity, omega;
        float radius = 0;
        bool rim = false, visualOnly = false, serviceLift = false;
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
        std::string hierarchyPath;
        std::string meshName;
        int handle = -1;
        int group = -1;
        bool water = false;
        int stone = -1;
        int mooringDrive = -1;
        Vector3 ropeGradient;
        float ropeBias = 0;
        float localRadius = 0;
        VECTOR localExtent{};
        // Shared by all passes until a drive changes this instance.
        mutable MATRIX world{};
        mutable float radius = 0;
        mutable bool worldValid = false;
        Transform transform;
    };
    std::unordered_map<std::string, int> models;
    std::vector<Instance> objects;
    std::vector<BoxCollision> boxCollisions;
    std::vector<MeshCollision> meshCollisions;
    std::vector<PendulumDefinition> pendulums;
};
