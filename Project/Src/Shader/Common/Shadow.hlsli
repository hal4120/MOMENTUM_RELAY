// ‹ßŒi‚Æ‰“Œi‚Ì‰e‚ğ‹«ŠE‚ÅŠŠ‚ç‚©‚ÉØ‚è‘Ö‚¦‚éB
#ifndef DAYLIGHT_SHADOW_HLSLI
#define DAYLIGHT_SHADOW_HLSLI
#include "Daylight.hlsli"

Texture2D<float4> sunDepth : register(t8);

Texture2D<float4> farDepth : register(t7);
float Cascade(float3 position, float3 n, float ndl, bool distant, out float blend)
{
    blend = 0;
    float scale = distant ? 3.8 : 1;
    float4 q = mul(float4(position + n * shadow.z * scale * (1 - ndl), 1), distant ? farVP : sunVP);
    float3 proj = q.xyz / q.w;
    float edge = max(abs(proj.x), abs(proj.y));
    if (edge >= .998 || proj.z <= 0 || proj.z >= 1) return 1;
    blend = 1-smoothstep(.78,.996,edge);
    float2 pixel = (proj.xy * float2(.5,-.5) + .5) * (distant ? farResolution : shadow.x) - .5;
    float2 f = frac(pixel);
    float receiver = 1 - proj.z + shadow.y * (distant ? 2.25 : 1) * (1 + 2 * (1 - ndl));
    // d‚È‚è‡‚¤‚S‘g‚Ì‚R~‚R‚Ì[“x”äŠrŒ‹‰Ê‚ğ‘oüŒ`•âŠÔ‚·‚éB
    float occlusion = 0;
    [unroll] for (int y=-1; y<=2; ++y)
    [unroll] for (int x=-1; x<=2; ++x)
    {
        float wx = x == -1 ? 1-f.x : (x == 2 ? f.x : 1);
        float wy = y == -1 ? 1-f.y : (y == 2 ? f.y : 1);
        int3 address = int3(int2(pixel)+int2(x,y),0);
        float stored = distant ? farDepth.Load(address).r : sunDepth.Load(address).r;
        occlusion += wx * wy * (stored > receiver ? 1 : 0);
    }
    return 1 - shadow.w * (occlusion / 9);
}

float Visibility(float3 position, float3 n, float ndl)
{
    if (shadow.w <= 0 || ndl <= 0) return 1;
    float nearWeight,farWeight;
    float close = Cascade(position,n,ndl,false,nearWeight);
    float outside = 1;
    [branch] if (nearWeight<1 && farResolution>0)
    {
        float distant = Cascade(position,n,ndl,true,farWeight);
        outside = lerp(1,distant,farWeight);
    }
    return lerp(outside,close,nearWeight);
}

#endif
