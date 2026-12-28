// 透過部分を除き、光源に近い面ほど大きな値で深度を記録する。
#include "../Common/Daylight.hlsli"

float4 main(PS_INPUT i) : SV_TARGET
{
    float4 tex = diffuseMapTexture.Sample(diffuseMapSampler,i.uv);
    clip(tex.a - .35);
    return float4(1-i.svPos.z,0,0,1);
}
