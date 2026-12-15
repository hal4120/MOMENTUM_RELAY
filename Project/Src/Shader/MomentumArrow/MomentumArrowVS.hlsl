#include "MomentumArrowVarying.hlsli"
#define VS_OUTPUT MomentumArrowVarying
#include "../Common/Vertex/VertexShader3DHeader.hlsli"
#include "../Common/Vertex/ModelVertexTransform.hlsli"

VS_OUTPUT main(VS_INPUT input)
{
    VS_OUTPUT output;
    float3 viewPos = WorldToViewPosition(ModelToWorldPosition(input));
    output.svPos = ViewToProjection(viewPos);
    output.viewNormal = WorldToViewNormal(ModelToWorldNormal(input));
    return output;
}
