#include "MomentumArrowVarying.hlsli"

cbuffer MomentumArrowParameters : register(b4)
{
    float strength;
    float elapsed;
};

float4 main(MomentumArrowVarying input) : SV_TARGET
{
    const float3 cyan = float3(0.10, 0.78, 1.00);
    const float3 gold = float3(1.00, 0.76, 0.08);
    const float3 orange = float3(1.00, 0.29, 0.06);
    float3 energy = lerp(cyan, gold, smoothstep(0.0, 0.55, strength));
    energy = lerp(energy, orange, smoothstep(0.55, 1.0, strength));

    float3 normal = normalize(input.viewNormal);
    float lighting = 0.5 + 0.5 * dot(normal, normalize(float3(-0.35, 0.65, -0.68)));
    float pulse = 0.5 + 0.5 * sin(elapsed * lerp(3.0, 8.0, strength));
    float3 color = energy * lerp(0.55, 0.9, lighting);
    float glow = pulse * lerp(0.23, 0.58, strength);
    float3 hot = lerp(energy, float3(1.0, 1.0, 1.0), 0.65);

    return float4(lerp(color, hot, glow), 1.0);
}
