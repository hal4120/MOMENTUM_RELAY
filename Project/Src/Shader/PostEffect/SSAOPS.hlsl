// カメラ空間の線形深度から周囲の遮蔽を推定し、接地部分に陰影を付ける。
// 輪郭に黒い縁が出ないよう、各軸で深度差が小さい側を使う。
Texture2D<float> cameraDepth : register(t0);
cbuffer SSAOParams : register(b5)
{
    float2 invProjection;
    float radius;
    float intensity;
};

float3 ViewPoint(int2 p, float2 size)
{
    float z = cameraDepth.Load(int3(p,0));
    float2 xy = ((p+.5)/size * 2 - 1) * float2(1,-1);
    return float3(xy * invProjection,1) * z;
}

float3 Tangent(int2 p, int2 axis, float2 size, float3 center)
{
    float3 a = ViewPoint(p+axis,size)-center;
    float3 b = center-ViewPoint(p-axis,size);
    return abs(a.z)<abs(b.z) ? a : b;
}

float4 main(float4 pos : SV_POSITION) : SV_TARGET
{
    uint w,h;
    cameraDepth.GetDimensions(w,h);
    int2 p = int2(pos.xy);
    float2 size = float2(w,h);
    float3 center = ViewPoint(p,size);
    if (center.z < 1 || center.z > 8500) return 0;
    float3 n = normalize(cross(Tangent(p,int2(1,0),size,center),Tangent(p,int2(0,1),size,center)));
    float extent = clamp(radius * h / (2 * center.z * invProjection.y),3,38);
    float occ = 0;
    float2 dir = float2(1,0);
    [unroll] for (int k=0;k<16;++k)
    {
        float t = (k+1)/16.0;
        float2 offset = dir * (1 + t*t*extent);
        dir = float2(-.73737*dir.x - .67549*dir.y,.67549*dir.x - .73737*dir.y);
        float3 delta = ViewPoint(p+int2(round(offset)),size)-center;
        float d = max(length(delta),.01);
        occ += saturate(dot(n,delta)/d - .10) * saturate(1-d/radius);
    }
    return float4(.055,.045,.07, min(.28,occ*intensity/16) * (1-smoothstep(5000,8500,center.z)));
}
