#include "MomentumArrowVarying.hlsli"

cbuffer MomentumArrowParameters : register(b4)
{
    float strength;
    float elapsed;
    float halo;
    float motionCycle;
};

float4 main(MomentumArrowVarying input) : SV_TARGET
{
    float alongArrow = saturate(input.uv.x);
    const float3 green = float3(0.06, 1.0, 0.16);
    const float3 blue = float3(0.07, 0.39, 1.0);
    const float3 yellow = float3(1.0, 0.88, 0.01);
    const float3 red = float3(1.0, 0.025, 0.035);
    float3 color = lerp(green, blue, saturate(strength * 3.0));
    color = lerp(color, yellow, saturate(strength * 3.0 - 1.0));
    color = lerp(color, red, saturate(strength * 3.0 - 2.0));
    float warmColor = smoothstep(0.45, 0.66, strength);
    float phase = elapsed * lerp(4.0, 8.0, strength);
    float pulse = saturate(0.56 + 0.32 * sin(phase) + 0.10 * sin(phase * 2.37 + 0.8));
    float facing = abs(dot(normalize(input.normalVS), normalize(input.positionVS)));
    float tip = smoothstep(0.65, 1.0, alongArrow);
    float3 white = float3(0.98, 0.99, 1.0);

    if (halo > 0.5)
    {
        float edgeFade = smoothstep(0.0, 0.94, facing);
        float tailFade = smoothstep(0.0, 0.30, alongArrow);
        float baseGlow = edgeFade * tailFade * (0.19 + 0.13 * pulse + warmColor * 0.10);

        // During the forward stroke, a band of light travels from tip to tail.
        float forwardProgress = saturate(motionCycle * 2.0);
        float sweep = smoothstep(0.0, 0.10, forwardProgress)
            * (1.0 - smoothstep(0.83, 1.0, forwardProgress));
        float bandWidth = lerp(0.15, 0.30, strength);
        float band = 1.0 - smoothstep(0.025, bandWidth, abs(alongArrow - (1.0 - forwardProgress)));
        float twist = input.uv.y - alongArrow * 2.5 - forwardProgress * 0.55;
        float threadWidth = lerp(0.82, 0.64, strength);
        float primary = smoothstep(threadWidth, 1.0, cos(twist * 6.2831853));
        float secondary = smoothstep(threadWidth, 1.0, cos((twist + 0.5) * 6.2831853));
        float strands = primary + secondary * smoothstep(0.28, 0.90, strength);
        float spiralGlow = sweep * band * strands * lerp(0.28, 0.78, strength);
        float alpha = saturate(baseGlow + spiralGlow);
        float3 glowColor = lerp(color, white, lerp(0.16, 0.025, warmColor) + spiralGlow * lerp(0.27, 0.08, warmColor));
        return float4(glowColor * alpha, alpha);
    }

    float alpha = 0.98 * smoothstep(0.0, 0.13, alongArrow);
    // Keep the lit core saturated, particularly at the yellow and red stages.
    float highlight = (0.10 + 0.20 * facing + 0.10 * pulse + 0.22 * tip)
        * lerp(1.0, 0.19, warmColor);
    float brightness = lerp(0.80, 1.0, saturate(facing * 0.72 + pulse * 0.28 + tip));
    return float4(lerp(color * brightness, white, highlight) * alpha, alpha);
}
