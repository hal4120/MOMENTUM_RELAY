// 街とキャラクターの通常描画。石畳の法線補正は街の描画時のみ適用する。
#include "../Common/Lighting.hlsli"
#include "../Common/Shadow.hlsli"
#include "../Common/Fog.hlsli"

#include "../Common/Pixel/ModelPixelCommon.hlsli"

Texture2D<float4> stoneNormals : register(t6);

float3 StoneNormal(PS_INPUT i, float3 n)
{
    uint w,h;
    stoneNormals.GetDimensions(w,h);
    if (w == 0 || h == 0) return n;
    float3 dx = ddx(i.worldPos), dy = ddy(i.worldPos);
    float2 du = ddx(i.uv), dv = ddy(i.uv);
    float det = du.x*dv.y-du.y*dv.x;
    if (abs(det)<1.e-12) return n;
    float3 t = normalize(dx*dv.y-dy*du.y)*sign(det);
    float3 b = normalize(dy*du.x-dx*dv.x)*sign(det);
    float3 detail = stoneNormals.SampleLevel(diffuseMapSampler,frac(i.uv),0).xyz*2-1;
    float footprint = max(length(du),length(dv))*w;
    float fade = 1-smoothstep(1.2,5.0,footprint);
    return normalize(n + (t*detail.x+b*detail.y)*(.67*fade));
}

float4 main(PS_INPUT i) : SV_TARGET
{
    float4 tex = diffuseMapTexture.Sample(diffuseMapSampler,i.uv);
    float4 base = tex * i.diffuse;
    if (materialMode < .5)
        return float4(FinalizeModelColor(CalcModelColor(base.rgb,i.vwPos,i.normal),i.vwPos),base.a);
    if (materialMode >= 1) base = tex * g_common.material.diffuse;
    float3 v = normalize(eye - i.worldPos);
    float3 n = SurfaceNormal(i,v);
    if (materialMode == 1) n = StoneNormal(i,n);
    float ndl = saturate(dot(n,toSun));
    float visibility = Visibility(i.worldPos,n,ndl);
    float depth = max(i.vwPos.z,0);
    if (debugView == 1) return float4((1-saturate(depth/atmosphere.y)).xxx,1);
    if (debugView == 2) return float4(visibility.xxx,1);
    if (debugView == 3) return float4(n*.5+.5,1);

    float3 lit = DaylightColor(base.rgb,n,v,ndl,visibility);
    // 接写では斜め上から柔らかく照らし、指や頬の陰影を残す。
    [branch] if (materialMode > 2)
    {
        float3 key = normalize(float3(.55,.82,-.32) + .48*v);
        float wrap = saturate(.32 + .68*dot(n,key));
        float edge = 1 - saturate(dot(n,v));
        float rim = edge*edge*edge * saturate(.45 + .55*n.y);
        float3 portrait = lit*(.81 + .12*wrap) + base.rgb*float3(.155,.124,.103)*wrap;
        portrait += float3(.105,.084,.058)*rim;

        // 手のひら付近にだけ点灯色を返す。距離はワールド座標のcm単位。
        float3 delta = komaLight.xyz - i.worldPos;
        float d2 = dot(delta,delta);
        float falloff = saturate(1 - d2/(42*42));
        float facing = saturate(.3 + .7*dot(n,delta)*rsqrt(max(d2,1)));
        portrait += float3(.012,.104,.116)*komaLight.w*falloff*falloff*facing;
        lit = lerp(lit,portrait,materialMode-2);
    }
    if (materialMode>=2)
    {
        float kind=g_common.material.power;
        if (abs(kind-201)<.25)
        {
            // Keep the whites and amber iris legible in shadow.
            lit=lerp(lit,tex.rgb,.38);
            base.a=1;
        }
        else if (abs(kind-202.5)<.75)
        {
            float3 ray=reflect(-v,n);
            float fresnel=.055+.945*pow(1-saturate(dot(n,v)),5);
            float3 sky=lerp(float3(.94,.89,.72),float3(.23,.6,.92),saturate(ray.y*1.6));
            float3 env=lerp(float3(.15,.105,.074),sky,smoothstep(-.09,.08,ray.y));
            float sun=pow(saturate(dot(ray,toSun)),280)*visibility;
            float stripe=1-smoothstep(.025,.085,abs(ray.y+.24*ray.x-.43));
            float3 tint=kind<202.5 ? float3(.024,.105,.14) : base.rgb;
            lit=lerp(tint*.68+lit*.14,env,.24+.63*fresnel)
                +float3(1,.9,.7)*sun*1.6+sky*stripe*.38;
            base.a=1;
        }
    }
    return float4(ApplyDaylightFog(lit,i.vwPos),base.a);
}
