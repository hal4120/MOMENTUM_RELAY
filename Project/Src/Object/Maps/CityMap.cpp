#include "CityMap.h"

#include "../../pch.h"

#include <array>
#include <cctype>
#include <cmath>
#include <algorithm>
#include <cstdlib>
#include <fstream>
#include <iterator>
#include <string>
#include <utility>

namespace {

    // Minimal reader for the known Stage-1 exporter schema (not a general JSON library).
    // Each object is a flat JSON object with scalar strings and numeric arrays.
    size_t SkipWs(const std::string& s, size_t p) {
        while (p < s.size() && std::isspace(static_cast<unsigned char>(s[p]))) ++p;
        return p;
    }

    bool FindValue(const std::string& s, const std::string& key, size_t& p) {
        const std::string needle = "\"" + key + "\"";
        p = s.find(needle);
        if (p == std::string::npos) return false;
        p = s.find(':', p + needle.size());
        if (p == std::string::npos) return false;
        p = SkipWs(s, p + 1);
        return p < s.size();
    }

    bool ReadString(const std::string& s, const std::string& key, std::string& out) {
        size_t p;
        if (!FindValue(s, key, p) || s[p] != '"') return false;
        ++p;
        out.clear();
        while (p < s.size()) {
            const char c = s[p++];
            if (c == '"') return true;
            if (c == '\\' && p < s.size()) {
                const char escaped = s[p++];
                if (escaped == '"' || escaped == '\\' || escaped == '/') out.push_back(escaped);
                else return false; // paths in this exporter use forward slashes
            }
            else out.push_back(c);
        }
        return false;
    }

    template<size_t N>
    bool ReadNumbers(const std::string& s, const std::string& key, std::array<float, N>& out) {
        size_t p;
        if (!FindValue(s, key, p) || s[p++] != '[') return false;
        for (size_t i = 0; i < N; ++i) {
            p = SkipWs(s, p);
            if (p >= s.size()) return false;
            const char* begin = s.c_str() + p;
            char* end = nullptr;
            out[i] = std::strtof(begin, &end);
            if (end == begin) return false;
            p = static_cast<size_t>(end - s.c_str());
            p = SkipWs(s, p);
            if (i + 1 < N) { if (p >= s.size() || s[p++] != ',') return false; }
        }
        p = SkipWs(s, p);
        return p < s.size() && s[p] == ']';
    }

    bool ReadNumber(const std::string& source, const std::string& key, float& value) {
        size_t position;
        if (!FindValue(source, key, position)) return false;
        const char* begin = source.c_str() + position;
        char* end = nullptr;
        value = std::strtof(begin, &end);
        return end != begin && std::isfinite(value);
    }

    bool ReadObjectArray(const std::string& source, const std::string& key,
        std::vector<std::string>& entries) {
        size_t position;
        if (!FindValue(source, key, position)) return true;
        if (source[position++] != '[') return false;
        while (position < source.size()) {
            position = SkipWs(source, position);
            if (position >= source.size()) return false;
            if (source[position] == ']') return true;
            if (source[position] == ',') { ++position; continue; }
            if (source[position] != '{') return false;
            const size_t start = position;
            bool quoted = false, escaped = false;
            int depth = 0;
            do {
                const char c = source[position++];
                if (quoted) {
                    if (escaped) escaped = false;
                    else if (c == '\\') escaped = true;
                    else if (c == '"') quoted = false;
                } else if (c == '"') quoted = true;
                else if (c == '{') ++depth;
                else if (c == '}') --depth;
            } while (position < source.size() && depth > 0);
            if (depth != 0) return false;
            entries.push_back(source.substr(start, position - start));
        }
        return false;
    }
    std::string Directory(const std::string& path) {
        const auto pos = path.find_last_of("/\\");
        return pos == std::string::npos ? std::string() : path.substr(0, pos + 1);
    }

}

int CityMap::LoadSharedModel(const std::string& path) {
    if (path.empty() || path.find("..") != std::string::npos || path.find(':') != std::string::npos ||
        path.front() == '/' || path.front() == '\\') return -1;
    if (const auto it = models.find(path); it != models.end()) return it->second;
    std::string full = modelRoot;
    if (!full.empty() && full.back() != '/' && full.back() != '\\') full += '/';
    full += path;
    if (!std::ifstream(full, std::ios::binary)) {
        printfDx("CityMap: missing model: %s\n", full.c_str());
        return -1;
    }
    const int handle = MV1LoadModel(full.c_str());
    if (handle >= 0) models.emplace(path, handle);
    else printfDx("CityMap: model load failed: %s\n", full.c_str());
    return handle;
}

bool CityMap::Load(const std::string& jsonPath, const std::string& assetRoot) {
    Release();
    std::ifstream file(jsonPath, std::ios::binary);
    if (!file) { printfDx("CityMap: cannot open %s\n", jsonPath.c_str()); return false; }
    const std::string json((std::istreambuf_iterator<char>(file)), std::istreambuf_iterator<char>());
    size_t arrayPos;
    if (!FindValue(json, "objects", arrayPos) || json[arrayPos] != '[') return false;
    const std::string root = assetRoot.empty() ? Directory(jsonPath) : assetRoot;
    modelRoot = root;
    size_t p = arrayPos + 1;
    size_t errors = 0;
    while (true) {
        p = SkipWs(json, p);
        if (p >= json.size()) { Release(); return false; }
        if (json[p] == ']') break;
        if (json[p] == ',') { ++p; continue; }
        if (json[p] != '{') { Release(); return false; }
        const size_t start = p;
        // Strings may contain braces, so track quoted sections as well.
        bool quoted = false, escaped = false;
        int depth = 0;
        do {
            const char c = json[p++];
            if (quoted) {
                if (escaped) escaped = false;
                else if (c == '\\') escaped = true;
                else if (c == '"') quoted = false;
            }
            else if (c == '"') quoted = true;
            else if (c == '{') ++depth;
            else if (c == '}') --depth;
        } while (p < json.size() && depth > 0);
        if (depth != 0) { Release(); return false; }
        const std::string item = json.substr(start, p - start);
        std::string path, mesh;
        std::array<float, 3> pos{}, scale{};
        std::array<float, 4> rot{};
        if (!ReadString(item, "modelFile", path) || !ReadString(item, "meshName", mesh) ||
            !ReadNumbers(item, "position", pos) || !ReadNumbers(item, "rotation", rot) ||
            !ReadNumbers(item, "scale", scale)) {
            ++errors; continue;
        }
        const int handle = LoadSharedModel(path);
        if (handle < 0) { ++errors; continue; }
        Instance instance;
        ReadString(item, "hierarchyPath", instance.hierarchyPath);
        instance.handle = handle;
        instance.water = mesh == "River" || mesh == "CentralFountainWater";
        // The alternating terraces use the masonry texture on odd paving levels.
        if (mesh.ends_with("Masonry") || mesh.ends_with("1Paving") || mesh.ends_with("3Paving")) instance.stone = 0;
        else if (mesh.ends_with("Paving")) instance.stone = 1;
        else if (mesh.ends_with("Promenade") || mesh == "MarketRing") instance.stone = 2;
        else if (mesh == "ArchBridge") instance.stone = 3;
        instance.meshName = std::move(mesh);
        instance.transform.pos = Vector3(pos[0], pos[1], pos[2]);
        instance.transform.rotation = Quaternion(rot[0], rot[1], rot[2], rot[3]);
        instance.transform.scale = Vector3(scale[0], scale[1], scale[2]);
        objects.push_back(std::move(instance));
    }
    //printfDx("CityMap: %d instances, %d models, %d skipped\n",
    //    static_cast<int>(objects.size()), static_cast<int>(models.size()), static_cast<int>(errors));
    // Optional collision array (older exports without it remain valid).
    size_t collisionArray;
    if (FindValue(json, "colliders", collisionArray) && json[collisionArray] == '[') {
        size_t cursor = collisionArray + 1;
        while (cursor < json.size()) {
            cursor = SkipWs(json, cursor);
            if (cursor >= json.size() || json[cursor] == ']') break;
            if (json[cursor] == ',') { ++cursor; continue; }
            if (json[cursor] != '{') break;
            const size_t begin = cursor;
            bool inString = false, escapedChar = false;
            int nesting = 0;
            do {
                const char c = json[cursor++];
                if (inString) {
                    if (escapedChar) escapedChar = false;
                    else if (c == '\\') escapedChar = true;
                    else if (c == '"') inString = false;
                }
                else {
                    if (c == '"') inString = true;
                    else if (c == '{') ++nesting;
                    else if (c == '}') --nesting;
                }
            } while (cursor < json.size() && nesting > 0);
            if (nesting != 0) break;
            const std::string entry = json.substr(begin, cursor - begin);
            std::string type;
            ReadString(entry, "type", type);
            if (type == "Mesh") {
                std::string path;
                if (!ReadString(entry, "meshFile", path) || path.empty() ||
                    path.find("..") != std::string::npos || path.find(':') != std::string::npos ||
                    path[0] == '/' || path[0] == '\\') {
                    ++errors; continue;
                }
                std::string full = root;
                if (!full.empty() && full.back() != '/' && full.back() != '\\') full += '/';
                full += path;
                std::ifstream meshFile(full);
                if (!meshFile) { printfDx("CityMap: missing collision mesh: %s\n", full.c_str()); ++errors; continue; }
                size_t vertexCount = 0, indexCount = 0;
                if (!(meshFile >> vertexCount >> indexCount) || vertexCount > 2000000 ||
                    indexCount > 6000000 || indexCount % 3 != 0) {
                    ++errors; continue;
                }
                MeshCollision mesh;
                ReadString(entry, "hierarchyPath", mesh.hierarchyPath);
                mesh.vertices.reserve(vertexCount);
                mesh.indices.reserve(indexCount);
                bool valid = true;
                for (size_t i = 0; i < vertexCount; ++i) {
                    float x, y, z;
                    if (!(meshFile >> x >> y >> z)) { valid = false; break; }
                    mesh.vertices.emplace_back(
                        (x - 125.0f) * 150.0f - 264.0f,
                        y * 150.0f,
                        (z - 100.0f) * 150.0f + 712.0f);
                }
                for (size_t i = 0; valid && i < indexCount; ++i) {
                    unsigned int index;
                    if (!(meshFile >> index) || index >= vertexCount) { valid = false; break; }
                    mesh.indices.push_back(index);
                }
                if (!valid || mesh.vertices.empty() || mesh.indices.empty()) { ++errors; continue; }
                meshCollisions.push_back(std::move(mesh));
                continue;
            }
            std::array<float, 3> center{}, size{};
            std::array<float, 4> rotation{};
            if (!ReadNumbers(entry, "center", center) ||
                !ReadNumbers(entry, "size", size) ||
                !ReadNumbers(entry, "rotation", rotation)) continue;
            if (size[0] <= 0.0f || size[1] <= 0.0f || size[2] <= 0.0f) continue;
            BoxCollision box;
            constexpr float MAP_SCALE = 150.0f;
            box.center = Vector3(
                (center[0] - 125.0f) * MAP_SCALE - 264.0f,
                center[1] * MAP_SCALE,
                (center[2] - 100.0f) * MAP_SCALE + 712.0f);
            box.size = Vector3(size[0] * MAP_SCALE, size[1] * MAP_SCALE, size[2] * MAP_SCALE);
            box.rotation = Quaternion(rotation[0], rotation[1], rotation[2], rotation[3]);
            boxCollisions.push_back(box);
        }
    }
    //printfDx("CityMap: %d box colliders, %d mesh colliders\n", static_cast<int>(boxCollisions.size()), static_cast<int>(meshCollisions.size()));
    std::vector<std::string> pendulumEntries;
    if (!ReadObjectArray(json, "pendulums", pendulumEntries)) { Release(); return false; }
    float mapVersion = 1.0f;
    if (!pendulumEntries.empty() &&
        (!ReadNumber(json, "version", mapVersion) || (mapVersion != 1.0f && mapVersion != 2.0f))) {
        Release();
        return false;
    }
    for (const std::string& entry : pendulumEntries) {
        PendulumDefinition definition;
        std::string path;
        std::array<float, 3> pivot{}, scale{};
        std::array<float, 4> rotation{};
        if (!ReadString(entry, "modelFile", path) || path.empty() ||
            path.find("..") != std::string::npos || path.find(':') != std::string::npos ||
            path.front() == '/' || path.front() == '\\' ||
            !ReadNumbers(entry, "pivot", pivot) || !ReadNumbers(entry, "rotation", rotation) ||
            !ReadNumbers(entry, "scale", scale) || !ReadNumber(entry, "length", definition.length) ||
            !ReadNumber(entry, "ballRadius", definition.ballRadius) ||
            !ReadNumber(entry, "initialAngle", definition.initialAngle) ||
            definition.length <= definition.ballRadius || definition.ballRadius <= 0.0f ||
            std::abs(definition.initialAngle) > 60.0f ||
            !std::all_of(pivot.begin(), pivot.end(), [](float v) { return std::isfinite(v); }) ||
            !std::all_of(rotation.begin(), rotation.end(), [](float v) { return std::isfinite(v); }) ||
            !std::all_of(scale.begin(), scale.end(), [](float v) { return std::isfinite(v) && v > 0; })) {
            ++errors; continue;
        }
        definition.modelPath = root;
        if (!definition.modelPath.empty() && definition.modelPath.back() != '/' &&
            definition.modelPath.back() != '\\') definition.modelPath += '/';
        definition.modelPath += path;
        std::ifstream modelFile(definition.modelPath, std::ios::binary);
        if (!modelFile) { ++errors; continue; }
        definition.pivot = Vector3((pivot[0] - 125.0f) * 150.0f - 264.0f,
            pivot[1] * 150.0f, (pivot[2] - 100.0f) * 150.0f + 712.0f);
        definition.rotation = Quaternion(rotation[0], rotation[1], rotation[2], rotation[3]).Normalized();
        definition.scale = Vector3(scale[0], scale[1], scale[2]) * 150.0f;
        // Version 1 already included the Unity object scale in the exported dimensions.
        definition.localLength = mapVersion == 1.0f ? definition.length / scale[1] : definition.length;
        definition.length *= mapVersion == 1.0f ? 150.0f : definition.scale.y;
        definition.ballRadius *= mapVersion == 1.0f ? 150.0f : definition.scale.x;
        pendulums.push_back(std::move(definition));
    }
    return !objects.empty() && errors == 0;
}

bool CityMap::ValidateLoadedModels()
{
    bool valid = true;
    for (const auto& [path, handle] : models) {
        if (MV1GetFrameNum(handle) > 0) { continue; }
        printfDx("CityMap: model load failed: %s\n", path.c_str());
        valid = false;
    }
    rivers.clear();
    // Conservative bounds around each shared X mesh's local origin.
    struct Bounds { float radius = 0; VECTOR extent{}; }; std::unordered_map<int,Bounds> radii;
    if (valid) for (auto& obj : objects) {
        if (obj.handle < 0) continue;
        auto [it, fresh] = radii.try_emplace(obj.handle);
        if (fresh) for (int i=0; i<MV1GetMeshNum(obj.handle); ++i) {
            const VECTOR lo = MV1GetMeshMinPosition(obj.handle, i);
            const VECTOR hi = MV1GetMeshMaxPosition(obj.handle, i);
            auto& extent = it->second.extent;
            extent.x = (std::max)({extent.x,fabsf(lo.x),fabsf(hi.x)});
            extent.y = (std::max)({extent.y,fabsf(lo.y),fabsf(hi.y)});
            extent.z = (std::max)({extent.z,fabsf(lo.z),fabsf(hi.z)});
            it->second.radius = (std::max)(it->second.radius, VSize(VGet(
                (std::max)(fabsf(lo.x),fabsf(hi.x)), (std::max)(fabsf(lo.y),fabsf(hi.y)),
                (std::max)(fabsf(lo.z),fabsf(hi.z)))));
        }
        // 描画と同じ変換で運河の平面を登録。噴水は泳げる水域に含めない。
        if (obj.meshName == "River") {
            const MATRIX world = obj.transform.GetWorldMatrix();
            for (int i=0; i<MV1GetMeshNum(obj.handle); ++i) {
                const VECTOR lo=MV1GetMeshMinPosition(obj.handle,i), hi=MV1GetMeshMaxPosition(obj.handle,i);
                rivers.push_back({MInverse(world),lo,hi,VTransform(hi,world).y*150.f});
            }
        }
        obj.localRadius = it->second.radius;
        obj.localExtent = it->second.extent;
        obj.worldValid = false;
    }
    return valid;
}

// Bindings reference the exact renderer order of the companion CityMap.json.
// Pivots and axes are in rest-world space. Apply child motion before its parent.
bool CityMap::LoadDrives(const std::string& path)
{
    std::ifstream input(path);
    std::string token;
    int version;
    if (!(input >> token >> version) || token != "CanalDrives" || (version != 1 && version != 2)) return false;
    if (version == 2) {
        size_t objectCount, meshCount;
        if (!(input >> objectCount >> meshCount) || objectCount != objects.size() ||
            meshCount != meshCollisions.size()) return false;
    }
    std::vector<size_t> removed;
    auto group = [&](Drive& d) {
        if (!(input >> d.group) || d.group < 0 || d.group > static_cast<int>(clocks.size())) return false;
        if (d.group == static_cast<int>(clocks.size())) clocks.emplace_back();
        return true;
    };
    auto read = [&](Vector3& v) { return bool(input >> v.x >> v.y >> v.z); };
    while (input >> token) {
        if (token == "drive") {
            Drive d{};
            if (!(input >> d.kind >> d.parent) || !read(d.pivot) || !read(d.axis) || !read(d.end)
                || !(input >> d.amount >> d.period >> d.phase) || d.period < 0.1f
                || d.parent < -1 || d.parent >= static_cast<int>(drives.size())
                || (d.kind != "Travel" && d.kind != "Spin" && d.kind != "Swing" && d.kind != "Cable")) return false;
            if (version == 2 && !group(d)) return false;
            drives.push_back(d);
        } else if (version == 2 && token == "rail") {
            Drive d{};
            d.kind = "Rail";
            d.parent = -1;
            size_t count;
            if (!group(d) || !read(d.pivot) || !read(d.axis) || !read(d.center) ||
                !(input >> d.radius >> d.period >> d.phase >> count) ||
                d.radius <= 0 || d.period < 1 || count < 2 || count > 100000) return false;
            d.path.resize(count);
            d.distances.resize(count);
            for (size_t i=0; i<count; ++i) {
                if (!read(d.path[i])) return false;
                if (i) d.distances[i] = d.distances[i-1] + (d.path[i]-d.path[i-1]).Length();
            }
            if (d.distances.back() <= 0) return false;
            drives.push_back(std::move(d));
        } else if (version == 2 && token == "pendulum") {
            if (pendulums.size() != 1) return false;
            auto& p = pendulums.front();
            if (!(input >> p.swingDegrees >> p.period >> p.phase) || p.period < .1f) return false;
        } else if (version == 2 && token == "remove") {
            size_t i;
            if (!(input >> i) || i >= meshCollisions.size() || (!removed.empty() && i <= removed.back())) return false;
            removed.push_back(i);
        } else if (token == "bind") {
            size_t index;
            int drive;
            if (!(input >> index >> drive) || index >= objects.size() || drive < 0
                || drive >= static_cast<int>(drives.size())) return false;
            const auto& t = objects[index].transform;
            if (version == 2) {
                auto& d = drives[drive];
                Vector3 center, size;
                if (!read(center) || !read(size)) return false;
                objects[index].group = d.group;
                if (d.kind != "Rail" && size.LengthSq() > d.size.LengthSq()) {
                    d.center = center;
                    d.size = size;
                }
            }
            if (drive >= 0 && objects[index].hierarchyPath.starts_with("17_WheelService/MovingDeck/"))
                drives[drive].serviceLift = true;
            if (objects[index].hierarchyPath == "15_UpperCanal/Wharves/GrandWaterwheel/Rotor/DriveShaft")
                upperWheel = drive;
            bindings.push_back({index, drive, t.pos, t.scale, t.rotation});
        } else if (token == "box") {
            Platform p{};
            if (!(input >> p.drive) || p.drive >= drives.size() || drives[p.drive].kind != "Travel"
                || !read(p.center) || !read(p.size)) return false;
            p.center = (p.center - Vector3(125,0,100)) * 150.0f + Vector3(-264,0,712);
            p.size *= 150.0f;
            platforms.push_back(p);
        } else return false;
    }
    for (const auto& mesh : meshCollisions) {
        if (mesh.hierarchyPath != "17_WheelService/InspectionDeck/Landing/BoxSurface" || mesh.vertices.empty()) continue;
        landingMin = mesh.vertices.front();
        landingMax = landingMin;
        for (const auto& v : mesh.vertices) {
            landingMin.x = (std::min)(landingMin.x,v.x);
            landingMin.z = (std::min)(landingMin.z,v.z);
            landingMax.x = (std::max)(landingMax.x,v.x);
            landingMax.y = (std::max)(landingMax.y,v.y);
            landingMax.z = (std::max)(landingMax.z,v.z);
        }
        hasLanding = true;
    }
    for (auto i = removed.rbegin(); i != removed.rend(); ++i)
        meshCollisions.erase(meshCollisions.begin() + *i);
    return input.eof() && !bindings.empty() && (version == 2 || !platforms.empty()) && BindWorkshop();
}

// 固定判定のまま残すと開放後も入口を塞ぐため、Unityの箱を可動判定に置き換える。
bool CityMap::BindWorkshop()
{
    constexpr auto root = "16_Workshop/";
    if (std::none_of(objects.begin(), objects.end(), [](const Instance& o) {
        return o.hierarchyPath.starts_with("16_Workshop/");
    })) return true;

    const int group = static_cast<int>(clocks.size());
    clocks.emplace_back().frozen = true;
    for (const std::string kind : {"ShutterControl", "Shutter"}) {
        const auto prefix = root + kind + "/";
        auto box = std::find_if(meshCollisions.begin(), meshCollisions.end(), [&](const MeshCollision& m) {
            return m.hierarchyPath == prefix + "BoxSurface";
        });
        if (box == meshCollisions.end()) return false;
        Vector3 lo = box->vertices.front(), hi = lo;
        for (const auto& v : box->vertices) {
            lo.x = (std::min)(lo.x,v.x); hi.x = (std::max)(hi.x,v.x);
            lo.y = (std::min)(lo.y,v.y); hi.y = (std::max)(hi.y,v.y);
            lo.z = (std::min)(lo.z,v.z); hi.z = (std::max)(hi.z,v.z);
        }
        Drive d{};
        d.kind = kind;
        d.parent = -1;
        d.group = group;
        d.period = 1.0f;
        d.center = (lo + hi - Vector3(-264,0,712)*2.f)/300.f + Vector3(125,0,100);
        d.size = (hi-lo)/150.f;
        d.pivot = d.center;
        const int id = static_cast<int>(drives.size());
        if (kind == "Shutter") shutterDrive = id;
        else workshopControl = id;
        bool found = false;
        for (size_t i=0; i<objects.size(); ++i) {
            auto& obj = objects[i];
            if (!obj.hierarchyPath.starts_with(prefix)) continue;
            obj.group = group;
            const auto& t = obj.transform;
            bindings.push_back({i,id,t.pos,t.scale,t.rotation});
            found = true;
        }
        if (!found) return false;
        drives.push_back(d);
        meshCollisions.erase(box);
    }
    for (const auto& box : meshCollisions) {
        if (box.hierarchyPath != "16_Workshop/Workbench/BoxSurface") continue;
        benchCenter = Vector3(0);
        for (const auto& v : box.vertices) benchCenter += v;
        benchCenter = benchCenter / static_cast<float>(box.vertices.size());
        const auto door = (drives[shutterDrive].center - Vector3(125,0,100))*150.f + Vector3(-264,0,712);
        benchFront = Vector3(door.x-benchCenter.x,0.f,door.z-benchCenter.z).Normalized();
        break;
    }
    return true;
}

bool CityMap::OnInspectionDeck(const Vector3& p) const
{
    return hasLanding && p.x >= landingMin.x && p.x <= landingMax.x &&
        p.z >= landingMin.z && p.z <= landingMax.z && std::abs(p.y-landingMax.y-82.5f) < 12.f;
}

bool CityMap::WheelStopped() const
{
    return upperWheel >= 0 && clocks[drives[upperWheel].group].frozen;
}

double CityMap::WheelTurns() const
{
    if (upperWheel < 0) return 0;
    const auto& d = drives[upperWheel];
    return clocks[d.group].seconds*d.amount/360.0;
}

Vector3 CityMap::WheelFaultPoint() const
{
    if (upperWheel < 0) return Vector3(0);
    const auto hub = (drives[upperWheel].pivot-Vector3(125,0,100))*150.f + Vector3(-264,0,712);
    return Vector3((landingMin.x+landingMax.x)*.5f-65.f,hub.y-35.f,landingMin.z-125.f);
}

void CityMap::InspectWheel(const Vector3& p)
{
    if (wheelJob == WheelJob::Waiting && AtWorkbench(p)) wheelJob = WheelJob::Fault;
    else if (wheelJob == WheelJob::Fault && WheelStopped() && OnInspectionDeck(p))
        wheelJob = WheelJob::Cleared;
}

float CityMap::WheelDistance(const Vector3& position) const
{
    if (upperWheel < 0) return -1.f;
    auto delta = drives[upperWheel].pivot - ((position - Vector3(-264,0,712))/150.f + Vector3(125,0,100));
    delta.y = 0;
    return delta.Length();
}

bool CityMap::WorkshopOpen() const
{
    return shutterDrive >= 0 && drives[shutterDrive].offset.y >= drives[shutterDrive].size.y*.99f;
}

bool CityMap::AtWorkbench(const Vector3& position) const
{
    if (!WorkshopOpen()) return false;
    const auto delta = position - benchCenter;
    return delta.Dot(benchFront) > 0 && delta.LengthSq() <= 285.f*285.f;
}

void CityMap::AdvanceMotion(float frames)
{
    if (clocks.empty()) return;
    for (auto& c : clocks) {
        if (c.frozen) continue;
        c.seconds += frames * c.rate / 60.0;
        c.rate += (1 - c.rate) * (std::min)(1.0f, frames / 45.0f);
    }
    Animate(0);
}

void CityMap::Animate(double elapsed)
{
    for (auto& d : drives) {
        const double seconds = d.group < 0 ? elapsed : clocks[d.group].seconds;
        const float t = static_cast<float>(0.5 - 0.5 * std::cos(6.283185307179586 * (d.phase + seconds / d.period)));
        const float phaseRate = DX_PI_F / d.period *
            static_cast<float>(std::sin(6.283185307179586 * (d.phase + seconds / d.period)));
        if (d.kind=="Shuttle_Z") {
            d.offset=Vector3::Zonly(d.amount*(2*t-1));
            d.velocity=Vector3::Zonly(2*d.amount*phaseRate);
            continue;
        }
        if (d.kind=="Hoist_Y") {
            d.offset=Vector3::Yonly(d.amount*t);
            d.velocity=Vector3::Yonly(d.amount*phaseRate);
            continue;
        }
        if (d.kind=="Cart_Z") {
            const float run=std::clamp(float(seconds)*cartSpeed,-d.amount,d.amount);
            d.offset=Vector3::Zonly(run);
            if (std::abs(run)>=d.amount) clocks[drives[bridge].group].frozen=false;
            continue;
        }
        if (d.kind=="Drawbridge_Hinge") {
            const float u=std::clamp(float(seconds)/1.35f,0.f,1.f);
            d.rotation=Quaternion::FromRotationZ(-d.amount*DX_PI_F/180.f*(1-u*u*(3-2*u)));
            continue;
        }
        if (d.kind=="ShortcutGate") {
            d.offset=Vector3::Yonly(-d.size.y*(std::min)(1.f,float(seconds)*1.5f));
            continue;
        }
        if (d.kind == "ShutterControl") continue;
        if (d.kind == "Shutter") {
            const float u = std::clamp(static_cast<float>(seconds / d.period),0.f,1.f);
            d.offset = Vector3::Yonly(d.size.y * u*u*(3.f-2.f*u));
            continue;
        }
        if (d.kind == "Heave") {
            d.offset = Vector3::Yonly(d.amount*(2.f*t-1.f));
        } else if (d.kind == "Jet") {
            d.velocity = d.axis * d.amount;
        } else if (d.kind == "Rail") {
            const float s = d.distances.back() * t;
            auto it = std::lower_bound(d.distances.begin()+1, d.distances.end(), s);
            const size_t i = it - d.distances.begin();
            const Vector3 dir = d.path[i] - d.path[i-1];
            const float span = d.distances[i] - d.distances[i-1];
            d.offset = d.path[i-1] - d.pivot + dir * (span > 0 ? (s-d.distances[i-1])/span : 0);
            d.velocity = dir.Normalized() * (phaseRate * d.distances.back());
            d.rotation = Quaternion::FromRotationY(std::atan2(dir.x, dir.z) - std::atan2(d.axis.x,d.axis.z));
        } else if (d.kind == "Travel" || d.kind == "Cable") {
            d.offset = d.axis * (d.amount * t);
            d.velocity = d.axis * (d.amount * phaseRate);
        } else {
            d.omega = d.axis * (d.amount * DX_PI_F / 180.0f * (d.kind == "Spin" ? 1 : phaseRate));
            const double degrees = d.amount * (d.kind == "Spin" ? seconds : t);
            d.rotation = Quaternion::FromAxisAngle(d.axis, static_cast<float>(std::fmod(degrees,360.0)) * DX_PI_F / 180.0f);
        }
    }
    for (const auto& rope : routeRopes) {
        const auto& d=drives[bridge];
        auto& obj=objects[rope.model];
        auto& t=obj.transform;
        const auto end=d.pivot+d.rotation.Rotate(rope.end-d.pivot);
        const auto dir=(end-rope.top).Normalized();
        t.pos=(rope.top+end)*.5f;
        t.scale.z=(end-rope.top).Length();
        t.rotation=dir.z<-.999999f ? Quaternion::FromRotationY(DX_PI_F)
            : Quaternion(-dir.y,dir.x,0,1+dir.z).Normalized();
        obj.worldValid=false;
    }
    for (const auto& b : bindings) {
        objects[b.model].worldValid = false;
        auto& t = objects[b.model].transform;
        t.pos = b.pos;
        t.scale = b.scale;
        t.rotation = b.rotation;
        for (int id = b.drive; id >= 0; id = drives[id].parent) {
            const Drive& d = drives[id];
            if (d.kind == "Heave") {
                if (objects[b.model].mooringDrive<0) t.pos += d.offset;
            } else if (d.kind == "Travel") t.pos += d.offset;
            else if (d.kind == "Cable") {
                const auto delta = d.end + d.offset - d.pivot;
                t.pos = d.pivot + delta * 0.5f;
                t.scale.y = delta.Length();
                const auto dir = delta.Normalized();
                // Shortest arc from local +Y, including a straight downward cable.
                t.rotation = dir.y < -0.999999f ? Quaternion::FromRotationX(DX_PI_F)
                    : Quaternion(dir.z, 0, -dir.x, 1 + dir.y).Normalized();
            } else {
                t.pos = d.pivot + d.offset + d.rotation.Rotate(t.pos - d.pivot);
                t.rotation = d.rotation * t.rotation;
            }
        }
    }
}

int CityMap::StoneTexture(int type) const
{
    for (const auto& obj : objects) {
        if (obj.stone != type || obj.handle < 0) continue;
        const int texture = MV1GetMaterialDifMapTexture(obj.handle,0);
        if (texture >= 0) return MV1GetTextureGraphHandle(obj.handle,texture);
    }
    return -1;
}

void CityMap::Draw(int selectedGroup, Pass pass, const int* normals) const
{
    if (pass == Pass::Legacy) SetUseLighting(FALSE);
    const bool directional = pass == Pass::SunDepth || pass == Pass::StaticSunDepth;
    const bool depth = directional || pass == Pass::CameraDepth;
    const bool clipBounds = depth || pass == Pass::Daylight || pass == Pass::DryCity;
    int activeNormal = -1;
    const MATRIX passView = clipBounds ? GetCameraViewMatrix() : MGetIdent();
    const MATRIX projection = clipBounds ? GetCameraProjectionMatrix() : MGetIdent();

    const float MAP_SCALE = 150.0f;

    // Unityマップの中心を原点付近へ移動
    const float MAP_CENTER_X = 125.0f;
    const float MAP_CENTER_Z = 100.0f;

    // ゲーム内での配置基準
    const Vector3 MAP_ORIGIN(-264.0f, 0.0f, 712.0f);

    for (const Instance& obj : objects) {
        if (obj.handle < 0) continue;
        if (pass == Pass::StaticSunDepth && obj.group >= 0) continue;
        if (pass == Pass::Water && !obj.water) continue;
        if ((depth || pass == Pass::DryCity) && obj.water) continue;
        const int highlighted = obj.group >= 0 && clocks[obj.group].selected ? obj.group : -1;
        if (!depth && highlighted != selectedGroup) continue;

        if (!obj.worldValid) {
            MATRIX& world = obj.world;
            world = obj.transform.GetWorldMatrix();
            if (obj.mooringDrive>=0) {
                const float dy = drives[obj.mooringDrive].offset.y;
                world.m[0][1] += obj.ropeGradient.x*dy;
                world.m[1][1] += obj.ropeGradient.y*dy;
                world.m[2][1] += obj.ropeGradient.z*dy;
                world.m[3][1] += obj.ropeBias*dy;
            }
            for (int row = 0; row < 4; ++row)
                for (int col = 0; col < 3; ++col)
                    world.m[row][col] *= MAP_SCALE;
            world.m[3][0] += MAP_ORIGIN.x - MAP_CENTER_X * MAP_SCALE;
            world.m[3][1] += MAP_ORIGIN.y;
            world.m[3][2] += MAP_ORIGIN.z - MAP_CENTER_Z * MAP_SCALE;
            const auto& scale = obj.transform.scale;
            obj.radius = MAP_SCALE * obj.localRadius *
                (std::max)({fabsf(scale.x),fabsf(scale.y),fabsf(scale.z)});
            if (obj.mooringDrive>=0)
                obj.radius += MAP_SCALE*obj.localRadius*obj.ropeGradient.Length()*drives[obj.mooringDrive].amount;
            obj.worldValid = true;
        }
        const MATRIX& world = obj.world;
        if (clipBounds && obj.localRadius > 0) {
            const float radius = obj.radius;
            const VECTOR center = VTransform(VGet(world.m[3][0],world.m[3][1],world.m[3][2]),passView);
            if (directional) {
                // Project the local box onto the light axes. Never reject by camera visibility.
                auto outside = [&](int axis, float distance) {
                    float excess = fabsf(distance) - 1.f / fabsf(projection.m[axis][axis]);
                    if (excess <= 0) return false;
                    if (excess > radius) return true;
                    auto span = [&](int row) {
                        return fabsf(world.m[row][0]*passView.m[0][axis] +
                                     world.m[row][1]*passView.m[1][axis] +
                                     world.m[row][2]*passView.m[2][axis]);
                    };
                    const VECTOR& d = obj.localExtent;
                    return excess > d.x*span(0) + d.y*span(1) + d.z*span(2) + 1.f;
                };
                if (outside(0,center.x) || outside(1,center.y)) continue;
            } else {
                if (center.z + radius < 0 || (depth && center.z - radius > 8800)) continue;
                if ((fabsf(center.x)-radius)*fabsf(projection.m[0][0]) > center.z+radius ||
                    (fabsf(center.y)-radius)*fabsf(projection.m[1][1]) > center.z+radius) continue;
            }
        }
        const int normal = normals && obj.stone >= 0 ? normals[obj.stone] : -1;
        if (activeNormal != normal) {
            SetUseTextureToShader(6,normal);
            activeNormal = normal;
        }
        MV1SetMatrix(obj.handle, world);
        MV1DrawModel(obj.handle);
    }


    // 他のモデルに影響しないよう戻す
    if (activeNormal >= 0) SetUseTextureToShader(6,-1);
    if (pass == Pass::Legacy) SetUseLighting(TRUE);
}

bool CityMap::RiverSurface(const Vector3& point,float& height) const
{
    const auto p=(point-Vector3(-264,0,712))/150.f+Vector3(125,0,100);
    for (const auto& river : rivers) {
        auto local=VTransform(VGet(p.x,river.height/150.f,p.z),river.inverse);
        if (local.x<river.lo.x || local.x>river.hi.x || local.z<river.lo.z || local.z>river.hi.z) continue;
        height=river.height;
        return true;
    }
    return false;
}

void CityMap::Release() {
    rivers.clear();
    upperWheel = -1;
    wheelJob = WheelJob::Waiting;
    hasLanding = false;
    shutterDrive = workshopControl = workshopFan = -1;
    benchFront = Vector3(0);
    clocks.clear();
    shuttle=cart=bridge=hoist=shortcut=-1;
    launched=arrived=false;
    cartSpeed=0;
    landingSize=Vector3(0);
    routeRopes.clear();
    bridgeRails.clear();
    drives.clear();
    relayGates.clear();
    bindings.clear();
    platforms.clear();
    pendulums.clear();
    boxCollisions.clear();
    meshCollisions.clear();
    objects.clear();
    for (auto& entry : models) if (entry.second >= 0) MV1DeleteModel(entry.second);
    models.clear();
}
