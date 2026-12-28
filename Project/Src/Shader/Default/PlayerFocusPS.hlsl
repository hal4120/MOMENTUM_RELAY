#include "../Common/VertexToPixelHeader.hlsli"
#define PS_INPUT VertexToPixelLit
#include "../Common/Pixel/PixelShader3DHeader.hlsli"
#include "../Common/Pixel/ModelPixelCommon.hlsli"

float4 main(PS_INPUT i) : SV_TARGET
{
    const float opacity = 0.30f;
    float4 base = diffuseMapTexture.Sample(diffuseMapSampler, i.uv) * g_common.material.diffuse;
    float3 color = CalcModelColor(base.rgb, i.vwPos, i.normal);
    return float4(FinalizeModelColor(color, i.vwPos), base.a * opacity);
}
