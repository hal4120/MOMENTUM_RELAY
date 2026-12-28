#include "CityMap.h"
#include "../../pch.h"
#include <cmath>
#include <fstream>
#include <stdexcept>

// Unity の MarketRelay 階層から出力した配置。既存の街モデルと時計を再利用する。
void CityMap::LoadMarketRelay(const std::string& path)
{
    std::ifstream in(path);
    in.imbue(std::locale::classic());
    auto check = [&](bool ok) {
        if (!ok) throw std::runtime_error("Invalid relay data: " + path);
    };
    auto vector = [&](Vector3& v) { in >> v.x >> v.y >> v.z; };
    auto rotation = [&](Quaternion& q) { in >> q.x >> q.y >> q.z >> q.w; };
    auto world = [](Vector3 p) {
        return (p - Vector3(125,0,100))*150.0f + Vector3(-264,0,712);
    };
    std::string tag;
    int version, gates, count, parts, boxes;
    check((in >> tag >> version >> gates >> count >> parts >> boxes) &&
        tag == "MarketRelay" && version == 1 && gates >= 2 && count >= 0 && parts >= 0 && boxes >= 0);
    relayGates.clear();
    for (int i=0; i<gates; ++i) {
        RelayGate gate{};
        vector(gate.position);
        in >> gate.jump;
        check(in.get() == ' ' && std::getline(in,gate.label) && !gate.label.empty());
        gate.position = world(gate.position);
        relayGates.push_back(std::move(gate));
    }
    firstRelayClock = clocks.size();
    const int base = static_cast<int>(drives.size());
    for (int i=0; i<count; ++i) {
        Drive d{};
        in >> d.kind >> d.parent;
        vector(d.pivot);
        vector(d.axis);
        vector(d.center);
        vector(d.size);
        rotation(d.colliderRotation);
        in >> d.radius >> d.amount >> d.period >> d.phase >> d.rim;
        check(in && d.parent >= -1 && d.parent < i && d.period > 0 &&
            (d.kind == "Spin" || d.kind == "Travel" || d.kind == "Swing" || d.kind == "Jet"));
        if (d.parent >= 0) {
            // 車輪などの子は親と同時に停止し、独立した奪取対象にはしない。
            d.parent += base;
            d.group = drives[d.parent].group;
            d.visualOnly = true;
        } else {
            d.group = static_cast<int>(clocks.size());
            clocks.emplace_back();
        }
        drives.push_back(std::move(d));
    }
    for (int i=0; i<parts; ++i) {
        Instance obj;
        int id;
        std::string file;
        in >> file >> id;
        auto& t = obj.transform;
        vector(t.pos);
        vector(t.scale);
        rotation(t.rotation);
        in >> obj.water;
        check(in && id >= -1 && id < count && models.count(file));
        obj.handle = models.at(file);
        if (id >= 0) {
            id += base;
            obj.group = drives[id].group;
            bindings.push_back({objects.size(), id, t.pos, t.scale, t.rotation});
        }
        objects.push_back(std::move(obj));
    }
    for (int i=0; i<boxes; ++i) {
        BoxCollision b;
        vector(b.center);
        vector(b.size);
        rotation(b.rotation);
        check(!in.fail());
        boxCollisions.push_back({world(b.center),b.size*150.0f,b.rotation});
    }
    residents.clear();
    hasApproach = false;
    workshopFan = -1;
    if (in >> tag) {
        int id;
        check(tag == "WorkshopFan" && (in >> id) && id >= 0 && id < count &&
            drives[base+id].kind == "Spin");
        if (in >> tag) {
            check(tag == "WorkshopApproach");
            vector(approachStart);
            vector(bridgeCargo);
            check(!in.fail());
            while (in >> tag) {
                Resident npc{};
                if (tag == "Grocer") npc.type = tag; // Original single placement.
                else check(tag == "NPC" && (in >> npc.type));
                vector(npc.feet);
                in >> npc.yaw;
                check(!in.fail());
                npc.feet = world(npc.feet);
                residents.push_back(npc);
            }
            approachStart = world(approachStart);
            bridgeCargo = world(bridgeCargo);
            hasApproach = true;
        }
        workshopFan = base + id;
    }
}

bool CityMap::WorkshopStart(Vector3& position) const
{
    if (workshopFan < 0 || shutterDrive < 0) return false;
    position = hasApproach ? approachStart : WorkshopEntry();
    return true;
}

Vector3 CityMap::WorkshopEntry() const
{
    auto p = (drives[workshopFan].center + drives[workshopControl].center)*.5f;
    p.x += 4.3f;
    p.y = .55f;
    return (p - Vector3(125,0,100))*150.f + Vector3(-264,0,712);
}

bool CityMap::WorkshopHint(const Vector3& player, bool holding) const
{
    if (workshopFan < 0 || shutterDrive < 0 || !clocks[drives[shutterDrive].group].frozen) return false;
    const auto& d = drives[holding ? workshopControl : workshopFan];
    const auto focus = (d.center - Vector3(125,0,100))*150.f + Vector3(-264,0,712);
    return (focus-player).LengthSq() < 1800.f*1800.f;
}

void CityMap::DrawJets() const
{
    for (const auto& d : drives) {
        if (d.kind != "Jet") continue;
        const auto& clock = clocks[d.group];
        const auto color = clock.selected ? GetColor(255,228,120) : GetColor(112,224,255);
        const auto origin = (d.pivot-Vector3(125,0,100))*150.0f + Vector3(-264,0,712);
        if (CheckCameraViewClip_Box((origin-Vector3(105,20,105)).ToVECTOR(),
            (origin+Vector3(105,340,105)).ToVECTOR())) continue;
        for (int i=0; i<54; ++i) {
            const float angle = i*2.39996f;
            const double cycle = clock.seconds*.95 + i/54.0;
            const float t = static_cast<float>(cycle-std::floor(cycle));
            const float spread = 85*t*t;
            const auto p = origin+Vector3(cosf(angle)*spread, 1260*t*(1-t), sinf(angle)*spread);
            DrawSphere3D(p.ToVECTOR(), 15.0f-7*t, 5, color, GetColor(255,255,255), TRUE);
        }
    }
}

void CityMap::ResetMarketDrives()
{
    // 試走ごとに車両・振り子を同じ位相に戻す。通常マップ側の時計は維持する。
    for (size_t i=firstRelayClock; i<clocks.size(); ++i) clocks[i] = Clock{};
}
