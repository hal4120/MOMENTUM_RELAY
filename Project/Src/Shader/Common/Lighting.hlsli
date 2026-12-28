#ifndef DAYLIGHT_LIGHTING_HLSLI
#define DAYLIGHT_LIGHTING_HLSLI
#include "Daylight.hlsli"

float3 SurfaceNormal(PS_INPUT i, float3 v)
{
    float3 n = i.worldNormal;
    if (dot(n,n) < 1.e-10) n = cross(ddy(i.worldPos),ddx(i.worldPos));
    n *= rsqrt(max(dot(n,n),1.e-12));
    // Unity から出力したモデルの反転した法線を視点側に揃える。
    if (dot(n,v) < 0) n = -n;
    return n;
}

float3 DaylightColor(float3 base, float3 n, float3 v, float ndl, float visibility)
{
    float3 sky = lerp(float3(.46,.41,.39),float3(.55,.63,.78),n.y*.5+.5);
    float3 sunlight = float3(.61,.54,.43) * ndl * visibility;
    float3 lit = max(base.rgb,0) * sqrt(sky + sunlight);
    float highlight = pow(saturate(dot(n,normalize(toSun+v))),32) * ndl;
    lit += float3(.036,.032,.024) * highlight * visibility;
    lit = lerp(dot(lit,float3(.2126,.7152,.0722)).xxx,lit,atmosphere.w);
    return lit;
}

#endif
