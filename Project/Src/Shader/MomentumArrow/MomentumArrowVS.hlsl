#include "../Common/Vertex/VertexInputType.hlsli"
#define VERTEX_INPUT DX_VERTEX3DSHADER
#include "../Common/Vertex/VertexShader3DHeader.hlsli"
#include "MomentumArrowVarying.hlsli"

struct ArrowVertexInput
{
    float3 positionWS : POSITION0;
    float4 sparePosition : POSITION1;
    float3 normal : NORMAL0;
    float3 tangent : TANGENT0;
    float3 binormal : BINORMAL0;
    float4 diffuse : COLOR0;
    float4 specular : COLOR1;
    float2 uv : TEXCOORD0;
    float2 drawParameters : TEXCOORD1;
};

MomentumArrowVarying main(ArrowVertexInput input)
{
    MomentumArrowVarying output;
    float3 viewPosition = mul(float4(input.positionWS, 1.0), g_base.viewMatrix);
    output.position = mul(float4(viewPosition, 1.0), g_base.projectionMatrix);
    output.uv = input.uv;
    output.normalVS = mul(float4(input.normal, 0.0), g_base.viewMatrix);
    output.positionVS = viewPosition;
    return output;
}
