#include "CityMap.h"
#include "../../pch.h"
#include <cmath>
#include <fstream>
#include <stdexcept>

// Unity の仮組みを重ねる。船の足場より先に可動床を登録する。
void CityMap::LoadTutorialRoute(const std::string& path)
{
    std::ifstream in(path);
    in.imbue(std::locale::classic());
    auto check = [&](bool ok) {
        if (!ok) throw std::runtime_error("Invalid tutorial route: " + path);
    };
    auto vec = [&](Vector3& v) { in >> v.x >> v.y >> v.z; };
    auto rot = [&](Quaternion& q) { in >> q.x >> q.y >> q.z >> q.w; };
    auto world = [](Vector3 p) { return (p - Vector3(125, 0, 100)) * 150.f + Vector3(-264, 0, 712); };
    std::string tag, name;
    int version;
    check((in >> tag >> version) && tag == "TutorialRoute" && version == 1);
    // 既存の駆動部が参照するモデル番号を維持し、旧橋だけ描画と衝突から外す。
    auto old = [](const auto& item) {
        return item.hierarchyPath.starts_with("15_UpperCanal/Walkways/Bridge358/");
    };
    for (auto& obj : objects)
        if (old(obj)) obj.handle = -1;
    std::erase_if(meshCollisions, old);
    auto drive = [&](const char* kind) {
        Drive d{};
        check((in >> tag >> d.kind) && tag == "Drive" && d.kind == kind);
        vec(d.pivot);
        d.parent = -1;
        d.period = 1;
        d.group = int(clocks.size());
        clocks.emplace_back();
        drives.push_back(d);
        return int(drives.size() - 1);
    };
    shuttle = drive("Shuttle_Z");
    cart = drive("Cart_Z");
    bridge = drive("Drawbridge_Hinge");
    hoist = drive("Hoist_Y");
    shortcut = drive("ShortcutGate");
    check((in >> tag >> drives[shuttle].amount >> drives[cart].amount >> drives[bridge].amount >>
           drives[hoist].amount) &&
          tag == "Limits");
    drives[shuttle].period = 3.2f;
    drives[hoist].period = 3.f;
    drives[hoist].serviceLift = true;
    for (int i : {cart, bridge, shortcut})
        clocks[drives[i].group].frozen = true;
    while (in >> tag)
    {
        int id = -1;
        if (tag != "Rope")
        {
            check((in >> id) && id >= -1 && id <= shortcut - shuttle);
            if (id >= 0) id += shuttle;
        }
        if (tag == "Box")
        {
            BoxCollision b{};
            in >> name;
            vec(b.center);
            vec(b.size);
            rot(b.rotation);
            if (id < 0)
            {
                boxCollisions.push_back({world(b.center), b.size * 150.f, b.rotation});
                if (name == "Landing")
                {
                    landing = b.center;
                    landingSize = b.size;
                }
            }
            else if (id == bridge && (name == "Post" || name == "Rail"))
            {
                bridgeRails.push_back(b);
            }
            else if (name == "Deck" || name == "Weight" || name == "Door")
            {
                auto& d = drives[id];
                d.center = b.center;
                d.size = b.size;
                if (id == cart)
                {
                    d.size.y += .55f;
                    d.center.y -= .275f;
                }
                if (id == hoist || id == shuttle)
                    platforms.push_back({size_t(id), world(b.center), b.size * 150.f});
            }
        }
        else
        {
            check(tag == "Part" || tag == "Rope");
            Instance obj;
            std::string file;
            in >> file;
            obj.handle = LoadSharedModel(file);
            check(obj.handle >= 0);
            auto& t = obj.transform;
            if (tag == "Rope")
            {
                RouteRope rope{objects.size()};
                vec(rope.top);
                vec(rope.end);
                in >> t.scale.x;
                t.scale.y = t.scale.x;
                routeRopes.push_back(rope);
                obj.group = drives[bridge].group;
            }
            else
            {
                vec(t.pos);
                vec(t.scale);
                rot(t.rotation);
                if (id >= 0)
                {
                    obj.group = drives[id].group;
                    bindings.push_back({objects.size(), id, t.pos, t.scale, t.rotation});
                }
            }
            objects.push_back(std::move(obj));
        }
        check(!in.fail());
    }
    for (int i = shuttle; i <= shortcut; ++i)
        check(drives[i].size.y > 0);
    check(landingSize.y > 0 && routeRopes.size() == 2);
}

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
    const size_t firstPart = objects.size();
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
        check(in && id >= -1 && id < count);
        obj.handle = LoadSharedModel(file);
        check(obj.handle >= 0);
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
                if (tag == "Boat")
                {
                    int hull, boxes, ropes;
                    Drive wave{};
                    in >> hull >> wave.amount >> wave.period >> wave.phase >> boxes >> ropes;
                    check(in && hull >= 0 && hull < parts && wave.amount >= 0 && wave.period > 0 && boxes > 0 &&
                          ropes >= 0 && ropes < parts);
                    wave.kind = "Heave";
                    wave.parent = -1;
                    wave.group = static_cast<int>(clocks.size());
                    wave.visualOnly = true;
                    clocks.emplace_back();
                    const int drive = static_cast<int>(drives.size());
                    drives.push_back(wave);
                    auto bind = [&](int part) -> Instance& {
                        check(part >= 0 && part < parts);
                        auto& obj = objects[firstPart + part];
                        check(obj.group < 0);
                        obj.group = wave.group;
                        const auto& t = obj.transform;
                        bindings.push_back({firstPart + part, drive, t.pos, t.scale, t.rotation});
                        return obj;
                    };
                    bind(hull);
                    for (int j = 0; j < boxes; ++j)
                    {
                        Platform p{};
                        check((in >> tag) && tag == "Hull");
                        vector(p.center);
                        vector(p.size);
                        rotation(p.orientation);
                        check(!in.fail());
                        p.drive = drive;
                        p.floating = true;
                        p.center = world(p.center);
                        p.size *= 150.f;
                        platforms.push_back(p);
                    }
                    for (int j = 0; j < ropes; ++j)
                    {
                        int part;
                        check((in >> tag >> part) && tag == "Moor");
                        auto& obj = bind(part);
                        obj.mooringDrive = drive;
                        vector(obj.ropeGradient);
                        check(static_cast<bool>(in >> obj.ropeBias));
                    }
                    continue;
                }
                if (tag == "Walk")
                {
                    check(!residents.empty());
                    WalkPoint point{};
                    vector(point.feet);
                    in >> point.yaw;
                    check(!in.fail());
                    point.feet = world(point.feet);
                    residents.back().route.push_back(point);
                    continue;
                }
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

CityMap::Commute CityMap::GuideCommute(const Vector3& p, Vector3& target) const
{
    const auto point = [&](int i) {
        return (drives[i].center + drives[i].offset - Vector3(125, 0, 100)) * 150.f + Vector3(-264, 0, 712);
    };
    const auto& deck = drives[shuttle];
    const auto& span = drives[bridge];
    if (arrived)
    {
        target = benchCenter;
        return Commute::Done;
    }
    if (!cartSpeed)
    {
        target = point(shuttle);
        if (!clocks[deck.group].frozen) return Commute::Take;
        target = point(cart);
        return p.x > point(shuttle).x - deck.size.x * 55.f ? Commute::Carry : Commute::Give;
    }
    target = point(bridge);
    if (clocks[span.group].seconds < 1.35) return Commute::Opening;
    if (p.x > target.x - span.size.x * 75.f)
    {
        target.x -= span.size.x * 75.f;
        return Commute::Cross;
    }
    target = point(hoist);
    if (!clocks[drives[hoist].group].frozen && !launched) return Commute::Lift;
    target = (landing - Vector3(125, 0, 100)) * 150.f + Vector3(-264, 0, 712);
    return launched ? Commute::Land : Commute::Launch;
}

bool CityMap::UpdateCommute(const Vector3& p, bool grounded, Vector3& recovery)
{
    if (arrived) return false;
    const auto pos = (p - Vector3(-264, 0, 712)) / 150.f + Vector3(125, 0, 100);
    const auto& deck = drives[shuttle];
    const auto& span = drives[bridge];
    // 橋の下に落ちたら開通状況に応じて岸に戻す。
    if (pos.y < deck.pivot.y - .65f && std::abs(pos.z - deck.pivot.z) < 7.f &&
        pos.x > span.center.x - span.size.x && pos.x < deck.center.x + deck.size.x)
    {
        auto shore = deck.pivot + Vector3::Xonly(deck.size.x * .5f + 1.3f);
        if (clocks[span.group].seconds >= 1.35) shore = span.pivot - Vector3::Xonly(span.size.x + 1.f);
        recovery = (shore - Vector3(125, 0, 100)) * 150.f + Vector3(-264, 0, 712) + Vector3::Yonly(110.f);
        launched = false;
        return true;
    }
    if (launched && grounded)
    {
        const auto delta = pos - landing;
        if (std::abs(delta.x) <= landingSize.x * .5f + .2f && std::abs(delta.z) <= landingSize.z * .5f + .2f &&
            delta.y >= landingSize.y * .5f - .05f && delta.y < 1.8f)
        {
            arrived = true;
            clocks[drives[shortcut].group].frozen = false;
            clocks[drives[shutterDrive].group].frozen = false;
        }
        else
            launched = false;
    }
    return false;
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
