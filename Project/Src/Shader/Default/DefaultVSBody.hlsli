#define DEFAULT_DAYLIGHT
#include "../Common/VertexToPixelHeader.hlsli"
#define VS_OUTPUT VertexToPixelLit
#include "../Common/Vertex/VertexShader3DHeader.hlsli"
#include "../Common/Vertex/ModelVertexTransform.hlsli"
#if VERTEX_INPUT == DX_MV1_VERTEX_TYPE_8FRAME
cbuffer OpeningFace : register(b6) { float4 expression; float4 rig; };

// スキニング前のHDモデル座標で、帽子や髪を避けて目元と口角だけを動かす。
float3 PoseFace(float3 p)
{
    float up = sign(p.z);
    p = float3(p.x,abs(p.z),p.y);
    float x = abs(p.x);
    if (x>.09 || p.y<1.565 || p.y>1.72 || abs(p.z)<.125) return float3(p.x,p.z,p.y*up);
    float dx = x-.048;
    float dy = p.y-1.677;
    float skin = 1-smoothstep(.168,.175,abs(p.z));
    float eye = skin*(1-smoothstep(.024,.038,abs(dx)));
    float lid = eye*(1-smoothstep(.023,.044,abs(dy)));
    float iris = eye*(1-smoothstep(.011,.023,abs(dy)));
    p.xy += expression.xy*iris*(1-expression.z);
    float crease = 1.670 + 4*dx*dx;
    p.y += (crease-p.y)*lid*expression.z*.955;
    float mouth = (1-smoothstep(.026,.046,x))*(1-smoothstep(.007,.026,abs(p.y-1.606)));
    float corner = mouth*smoothstep(.001,.029,x)*expression.w;
    p.y += .0036*corner;
    p.x += sign(p.x)*.002*corner;
    return float3(p.x,p.z,p.y*up);
}
#endif
VS_OUTPUT main(VS_INPUT input)
{
#if VERTEX_INPUT == DX_MV1_VERTEX_TYPE_8FRAME
    [branch] if (rig.z > .5)
    {
        // R15 is Z-up in the mesh, with Z mirrored on import.
        float orientation = sign(input.pos.z);
        float3 p = float3(input.pos.xy,abs(input.pos.z));
        float x = abs(p.x);
        float tag = input.uv0.x;
        if ((abs(tag-9)<.01 || abs(tag-7)<.01) && p.z<1.13 && p.z>.84)
        {
            float a = tag>8 ? rig.x : rig.y;
            float2 hinge = float2(tag>8 ? -.174 : -.154,1.076);
            float sn,cs;
            sincos(a,sn,cs);
            float2x2 turn = float2x2(cs,sn,-sn,cs);
            p.yz = hinge + mul(turn,p.yz-hinge);
            input.norm.yz = mul(turn,input.norm.yz*float2(1,orientation))*float2(1,orientation);
        }
        else if (x<.094 && p.z>1.565 && p.z<1.74 && p.y<-.12)
        {
            float dx=x-.0485;
            float close=expression.z;
            if (abs(g_common.material.power-201)<.25)
            {
                // Project the iris before closing the lids, without moving the eyeball.
                input.uv0.xy = .5 + float2(p.x-sign(p.x)*.0485-expression.x,
                    1.6758-p.z+expression.y)*float2(13.03,11.60);
                p.z=lerp(p.z,1.675,close*.96);
                p.y+=.005*close;
            }
            else
            {
                float lid=(1-smoothstep(.029,.043,abs(dx)))*(1-smoothstep(.022,.037,abs(p.z-1.675)));
                p.z=lerp(p.z,1.675+2*dx*dx,close*lid*.97);
                float brow=(1-smoothstep(.003,.012,abs(p.z-1.716)))*(1-smoothstep(.022,.032,abs(dx)));
                p.z+=brow*(.0016*expression.w-.001*close);
            }
            float mouth=(1-smoothstep(.026,.045,x))*(1-smoothstep(.008,.026,abs(p.z-1.605)));
            float corner=mouth*smoothstep(.001,.029,x)*expression.w;
            p.z+=.0036*corner;
            p.x+=sign(p.x)*.002*corner;
        }
        input.pos=float3(p.xy,p.z*orientation);
    }
    else if (any(expression)) input.pos = PoseFace(input.pos);
#endif
    VS_OUTPUT o = (VS_OUTPUT) 0;
    float3 wp = ModelToWorldPosition(input), wn = ModelToWorldNormal(input);
    float3 vp = WorldToViewPosition(wp), vn = WorldToViewNormal(wn);
    o.svPos = ViewToProjection(vp);
    o.vwPos = vp;
    o.worldPos = wp;
#if VERTEX_INPUT == DX_MV1_VERTEX_TYPE_1FRAME || VERTEX_INPUT == DX_MV1_VERTEX_TYPE_NMAP_1FRAME
    // 軸ごとの拡大率が違っても法線が面に垂直になるよう逆転置で変換する。
    float3x3 m = (float3x3)g_base.localWorldMatrix;
    float3 scaleSq = float3(dot(m[0],m[0]),dot(m[1],m[1]),dot(m[2],m[2]));
    wn = mul(input.norm / max(scaleSq, 1.e-12), m);
#endif
    o.worldNormal = wn;
    o.normal = vn;
    o.uv = input.uv0.xy;
    o.diffuse = input.diffuse;
    o.effectColor = 0;
    return o;
}
