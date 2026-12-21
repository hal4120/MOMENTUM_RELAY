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

bool CityMap::Load(const std::string& jsonPath, const std::string& assetRoot) {
    Release();
    std::ifstream file(jsonPath, std::ios::binary);
    if (!file) { printfDx("CityMap: cannot open %s\n", jsonPath.c_str()); return false; }
    const std::string json((std::istreambuf_iterator<char>(file)), std::istreambuf_iterator<char>());
    size_t arrayPos;
    if (!FindValue(json, "objects", arrayPos) || json[arrayPos] != '[') return false;
    const std::string root = assetRoot.empty() ? Directory(jsonPath) : assetRoot;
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
        // Never allow exported paths to escape the asset directory.
        if (path.find("..") != std::string::npos || path.find(':') != std::string::npos ||
            (!path.empty() && (path[0] == '/' || path[0] == '\\'))) {
            ++errors; continue;
        }
        int handle = -1;
        const auto it = models.find(path);
        if (it == models.end()) {
            std::string full = root;
            if (!full.empty() && full.back() != '/' && full.back() != '\\') full += '/';
            full += path;
            // The exported JSON points directly to a .x model. DxLib supports it.
            // Keep the original extension and relative path.
            std::ifstream modelFile(full, std::ios::binary);
            if (!modelFile) {
                printfDx("CityMap: missing model: %s\n", full.c_str());
                ++errors;
                continue;
            }
            modelFile.close();

            // Inherit the scene loader's async setting. Validate the handle after loading completes.
            handle = MV1LoadModel(full.c_str());

            if (handle < 0) {
                printfDx("CityMap: model load failed: %s\n", full.c_str());
                ++errors;
                continue;
            }

            models.emplace(path, handle);
        }
        else handle = it->second;
        Instance instance;
        instance.handle = handle;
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

bool CityMap::ValidateLoadedModels() const
{
    bool valid = true;
    for (const auto& [path, handle] : models) {
        if (MV1GetFrameNum(handle) > 0) { continue; }
        printfDx("CityMap: model load failed: %s\n", path.c_str());
        valid = false;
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
    for (auto i = removed.rbegin(); i != removed.rend(); ++i)
        meshCollisions.erase(meshCollisions.begin() + *i);
    return input.eof() && !bindings.empty() && (version == 2 || !platforms.empty());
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
        if (d.kind == "Rail") {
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
    for (const auto& b : bindings) {
        auto& t = objects[b.model].transform;
        t.pos = b.pos;
        t.scale = b.scale;
        t.rotation = b.rotation;
        for (int id = b.drive; id >= 0; id = drives[id].parent) {
            const Drive& d = drives[id];
            if (d.kind == "Travel") t.pos += d.offset;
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

void CityMap::Draw(int selectedGroup) const
{
    // マップ描画時だけライティングを無効化
    SetUseLighting(FALSE);

    const float MAP_SCALE = 150.0f;

    // Unityマップの中心を原点付近へ移動
    const float MAP_CENTER_X = 125.0f;
    const float MAP_CENTER_Z = 100.0f;

    // ゲーム内での配置基準
    const Vector3 MAP_ORIGIN(-264.0f, 0.0f, 712.0f);

    for (const Instance& obj : objects) {
        if (obj.handle < 0) continue;
        const int highlighted = obj.group >= 0 && clocks[obj.group].selected ? obj.group : -1;
        if (highlighted != selectedGroup) continue;

        MATRIX world = obj.transform.GetWorldMatrix();

        // モデルのサイズと配置座標を拡大
        for (int row = 0; row < 4; ++row) {
            for (int col = 0; col < 3; ++col) {
                world.m[row][col] *= MAP_SCALE;
            }
        }

        // マップ全体の配置を調整
        world.m[3][0] += MAP_ORIGIN.x - MAP_CENTER_X * MAP_SCALE;
        world.m[3][1] += MAP_ORIGIN.y;
        world.m[3][2] += MAP_ORIGIN.z - MAP_CENTER_Z * MAP_SCALE;

        MV1SetMatrix(obj.handle, world);
        MV1DrawModel(obj.handle);
    }


    // 他のモデルに影響しないよう戻す
    SetUseLighting(TRUE);
}

void CityMap::Release() {
    clocks.clear();
    drives.clear();
    bindings.clear();
    platforms.clear();
    pendulums.clear();
    boxCollisions.clear();
    meshCollisions.clear();
    objects.clear();
    for (auto& entry : models) if (entry.second >= 0) MV1DeleteModel(entry.second);
    models.clear();
}
