#include "MomentumArrowEffect.h"

#include <algorithm>
#include <cmath>

#include "../Shader/MomentumArrowShader.h"

void MomentumArrowEffect::DefaultCreateShader()
{
    arrowShader = new MomentumArrowShader();
    CreateShader(arrowShader);
    animationStart = GetNowHiPerformanceCount();
    previousDrawTime = animationStart;
    motionCycle = 0.0f;
}

void MomentumArrowEffect::DrawArrow(const Vector3& origin, const Vector3& arrowDirection,
                                  float arrowLength, float speed)
{
    if (IsFinished() || !arrowShader || !arrowShader->IsReady() || arrowLength <= 0.0f) { return; }

    const long long now = GetNowHiPerformanceCount();
    const float seconds = static_cast<float>(now - animationStart) * 0.000001f;
    const float deltaSeconds = std::clamp(
        static_cast<float>(now - previousDrawTime) * 0.000001f, 0.0f, 0.05f);
    previousDrawTime = now;

    const float strength = std::clamp((speed - 2.0f) / 22.0f, 0.0f, 1.0f);
    const float cyclesPerSecond = std::lerp(1.0f / 1.1f, 1.0f / 0.45f, strength);
    motionCycle = std::fmod(motionCycle + deltaSeconds * cyclesPerSecond, 1.0f);
    const float travel = (0.5f - 0.5f * std::cos(motionCycle * DX_TWO_PI_F)) * 0.12f;
    trans.pos = origin + arrowDirection * (arrowLength * travel);
    direction = arrowDirection;
    length = arrowLength;

    // 先に発光部を描き、その上に矢印の本体を重ねる。
    radiusScale = 1.45f;
    arrowShader->SetParameters(strength, seconds, motionCycle, true);
    ActorBase::Draw();

    radiusScale = 1.0f;
    arrowShader->SetParameters(strength, seconds, motionCycle, false);
    ActorBase::Draw();
}

void MomentumArrowEffect::SubDraw()
{
    struct Ring {
        float position;
        float radius;
    };
    // 矢印の尾から先端までの各断面の位置と半径。
    constexpr Ring profile[] = {
        {0.00f, 0.20f},
        {0.15f, 0.16f},
        {0.38f, 0.105f},
        {0.63f, 0.070f},
        {0.65f, 0.205f},
        {0.70f, 0.19f},
        {1.00f, 0.0f}
    };
    constexpr int ringCount = sizeof(profile) / sizeof(profile[0]);
    constexpr int sides = 32;
    constexpr int verticesPerRing = sides + 1;
    constexpr int triangleCount = (ringCount - 1) * sides * 2;

    const Vector3 reference = std::abs(direction.y) < 0.95f
        ? Vector3::Yonly(1.0f) : Vector3::Xonly(1.0f);
    const Vector3 side = direction.Cross(reference).Normalized();
    const Vector3 up = direction.Cross(side);
    VERTEX3DSHADER vertices[ringCount * verticesPerRing]{};
    unsigned short indices[triangleCount * 3]{};
    int index = 0;

    for (int segment = 0; segment < verticesPerRing; ++segment) {
        const float angle = DX_TWO_PI_F * segment / sides;
        const Vector3 radial = side * std::cos(angle) + up * std::sin(angle);

        for (int ring = 0; ring < ringCount; ++ring) {
            auto& vertex = vertices[ring * verticesPerRing + segment];
            const Ring shape = profile[ring];
            vertex.pos = (trans.pos + (direction * shape.position + radial * (shape.radius * radiusScale)) * length).ToVECTOR();
            vertex.norm = radial.ToVECTOR();
            vertex.u = shape.position;
            vertex.v = static_cast<float>(segment) / sides;

            if (ring == ringCount - 1 || segment == sides) { continue; }
            const auto start = static_cast<unsigned short>(ring * verticesPerRing + segment);
            const auto end = static_cast<unsigned short>(start + 1);
            const auto ahead = static_cast<unsigned short>(start + verticesPerRing);
            const auto aheadNext = static_cast<unsigned short>(end + verticesPerRing);
            indices[index++] = start;
            indices[index++] = end;
            indices[index++] = ahead;
            indices[index++] = end;
            indices[index++] = aheadNext;
            indices[index++] = ahead;
        }
    }

    DrawEffectMesh(Blend::Alpha, vertices, ringCount * verticesPerRing, indices, triangleCount);
}
