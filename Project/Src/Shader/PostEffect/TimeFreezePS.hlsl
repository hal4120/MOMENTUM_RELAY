#include "PostEffectHeader.hlsli"

float4 main(PS_INPUT input) : SV_TARGET
{
    uint width, height;
    sceneTexture.GetDimensions(width, height);
    float aspect = float(width) / max(float(height), 1.0);
    float2 centered = (input.uv - 0.5) * 2.0;
    float radius = length(centered * float2(1.0, 1.0 / aspect));
    float edge = smoothstep(0.27, 1.0, radius);
    float4 scene = GetSceneColor(input.uv);
    return float4(scene.rgb * (1.0 - 0.60 * edge), scene.a);
}
