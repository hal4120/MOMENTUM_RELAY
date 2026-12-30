// 水面の反射と屈折。水面を描く前のカラー画像とカメラ深度を参照する。
#include "../Common/Lighting.hlsli"
#include "../Common/Shadow.hlsli"
#include "../Common/Fog.hlsli"

Texture2D<float4> opaqueScene : register(t9);
Texture2D<float> viewDepth : register(t10);

// 各波は発生した水面に残し、泳者の移動には追従させない。
cbuffer SwimWaves : register(b6)
{
    float4 area; // 中心XZ、水面Y、波の数
    float4 rings[16]; // 発生位置XZ、経過秒、強さ
};

float2 ScreenUV(float4 q) { return q.xy/q.w*float2(.5,-.5)+.5; }

float3 WaterSurface(PS_INPUT i, float3 v, float visibility)
{
    float2 m = i.worldPos.xz/150;
    float t = water.x;
    float2 waves = float2(sin(dot(m,float2(3.5,1.8))+t*1.6)+.48*sin(m.y*8-t*2),
                          cos(dot(m,float2(1.1,-4.2))+t*1.25)+.55*cos(m.x*6+t));
    float foam=0;
    float2 offset=i.worldPos.xz-area.xy;
    [branch] if (area.w>0 && abs(i.worldPos.y-area.z)<2 && dot(offset,offset)<640000) {
        float noise=sin(m.x*42+t*4)*cos(m.y*37-t*3);
        [loop] for(int k=0;k<(int)area.w;k++) {
            float4 ring=rings[k];
            float2 delta=i.worldPos.xz-ring.xy;
            float age=ring.z, power=ring.w;
            float radius=9+age*(88+power*42);
            float d=length(delta);
            float x=(d-radius+noise*1.6+waves.x*1.5)/(4+age*4);
            float fade=power*saturate(1-age/1.45);
            float crest=saturate(1-abs(x));
            float inner=saturate(1-abs(x+2.3));
            foam+=fade*(crest*crest+.34*inner)*(.66+.31*noise);
            foam+=saturate(power-.64)*saturate(1-age*2.4)*saturate(1-d/82)*(.72+.48*noise);
            waves+=delta/max(1,d)*fade*(crest-inner)*2.8;
        }
    }
    float3 n = normalize(float3(waves.x*.018,1,waves.y*.022));
    float2 size = water.yz;
    float2 uv = i.svPos.xy/size;
    float z = i.vwPos.z;
    float floorZ = viewDepth.Load(int3(i.svPos.xy,0));
    float thickness = floorZ > 0 ? max(floorZ-z,0) : 1100;
    float2 refracted = clamp(uv + waves*float2(.004,.008)*saturate(thickness/90),.001,.999);
    float other = viewDepth.Load(int3(refracted*size,0));
    // 屈折先が水面より手前なら、岸を水中に引き込まないよう元の座標に戻す。
    if (other > 0 && other < z) refracted = uv;
    float3 below = opaqueScene.SampleLevel(diffuseMapSampler,refracted,0).rgb;
    float3 lagoon = lerp(float3(.12,.71,.71),float3(.045,.51,.57),saturate(thickness/1300));
    float3 body = lerp(below,lagoon,.48+.47*saturate(thickness/800))*(.74+.26*visibility);
    float3 ray = reflect(-v,n);
    float3 reflection = lerp(float3(.77,.86,.91),float3(.34,.67,.92),saturate(ray.y));
    // 反射方向に進み、不透明物の深度と交差する位置を探す。画面外では空の色を使う。
    float4 start = mul(float4(i.worldPos,1),cameraVP);
    float4 dir = mul(float4(ray,0),cameraVP);
    float travel = 25, previous = 0;
    [loop] for(int k=0;k<24;k++) {
        float4 q = start+dir*travel;
        float2 at = ScreenUV(q);
        if (q.w<10 || any(at<.002) || any(at>.998)) break;
        float sampleZ = viewDepth.Load(int3(at*size,0));
        float gap = q.w-sampleZ;
        if (sampleZ>0 && gap>=0 && gap<45+travel*.23) {
            // 岸と反射像の間に隙間ができないよう、交点を二分探索で絞り込む。
            float low = previous, high = travel;
            [unroll] for (int j=0;j<4;j++) {
                float mid = .5*(low+high);
                float4 h = start + dir*mid;
                float zHit = viewDepth.Load(int3(ScreenUV(h)*size,0));
                if (zHit > 0 && zHit <= h.w) high = mid;
                else low = mid;
            }
            at = ScreenUV(start+dir*high);
            float2 edge = min(at,1-at);
            float fade = saturate(min(edge.x,edge.y)*18);
            reflection = lerp(reflection,opaqueScene.SampleLevel(diffuseMapSampler,at,0).rgb,fade);
            break;
        }
        previous = travel;
        travel = travel*1.19+14;
    }
    float fresnel = .14+.61*pow(1-saturate(dot(n,v)),4);
    float glint = pow(saturate(dot(ray,toSun)),180)*visibility;
    float3 surface=lerp(body,reflection,fresnel)+float3(.65,.55,.38)*glint;
    return lerp(surface,float3(.82,.98,1)*(.78+.22*visibility),saturate(foam));
}

float4 main(PS_INPUT i) : SV_TARGET
{
    float4 tex = diffuseMapTexture.Sample(diffuseMapSampler,i.uv);
    float4 base = tex * i.diffuse;
    float3 v = normalize(eye - i.worldPos);
    float3 n = SurfaceNormal(i,v);
    float ndl = saturate(dot(n,toSun));
    float visibility = Visibility(i.worldPos,n,ndl);
    float3 lit = WaterSurface(i,v,visibility);
    return float4(ApplyDaylightFog(lit,i.vwPos),base.a);
}
