// 画面の仕上げ。色補正やブルームが操作表示にかからないよう、ＵＩより先に処理する。
Texture2D<float4> scene : register(t0);
Texture2D<float4> bloom : register(t1);
SamplerState linearSampler : register(s0);
cbuffer Finish : register(b5)
{
    float2 texel;
    float mode;
    float bloomAmount;
    float fxaaEnabled;
    float gradeEnabled;
    float exposure;
    float saturation;
    float immersion;
    float waterTime;
    float2 padding;
};

float3 Read(float2 uv)
{
    return scene.SampleLevel(linearSampler,clamp(uv,texel*.5,1-texel*.5),0).rgb;
}
float Luma(float3 c) { return dot(c,float3(.299,.587,.114)); }

float3 Fxaa(float2 uv, float3 center)
{
    float nw = Luma(Read(uv-texel));
    float ne = Luma(Read(uv+float2(texel.x,-texel.y)));
    float sw = Luma(Read(uv+float2(-texel.x,texel.y)));
    float se = Luma(Read(uv+texel));
    float low = min(Luma(center),min(min(nw,ne),min(sw,se)));
    float high = max(Luma(center),max(max(nw,ne),max(sw,se)));
    if (high-low < max(.04,high*.105)) return center;
    float2 dir = float2(sw+se-nw-ne,nw+sw-ne-se);
    float reduce = max((nw+ne+sw+se)*.03125,.0078125);
    dir = clamp(dir/(min(abs(dir.x),abs(dir.y))+reduce),-8,8)*texel;
    float3 a = .5*(Read(uv-dir/6)+Read(uv+dir/6));
    float3 b = a*.5+.25*(Read(uv-dir*.5)+Read(uv+dir*.5));
    float l = Luma(b);
    return l<low || l>high ? a : b;
}

float Height(int2 p, int2 size)
{
    return Luma(scene.Load(int3(uint2(p+size)%uint2(size),0)).rgb);
}

float4 main(float4 pos : SV_POSITION) : SV_TARGET
{
    float2 uv = pos.xy * texel * (mode == 1 ? 4 : 1);
    if (mode == 4) {
        // 石畳の目地から繰り返し可能な接空間法線マップを生成する。
        int2 p = int2(pos.xy), size = int2(round(1/texel));
        int2 x = int2(1,0), y = int2(0,1);
        float2 slope = float2(Height(p-x,size)-Height(p+x,size),Height(p-y,size)-Height(p+y,size));
        return float4(normalize(float3(slope*3.2,1))*.5+.5,1);
    }
    if (mode == 1) {
        float3 c = (Read(uv+texel)+Read(uv-texel)+Read(uv+float2(-texel.x,texel.y))
                    + Read(uv+float2(texel.x,-texel.y)))*.25;
        return float4(c*smoothstep(.64,.96,Luma(c)),1);
    }
    if (mode == 2 || mode == 3) {
        float2 d = mode == 2 ? float2(texel.x,0) : float2(0,texel.y);
        float3 c = Read(uv)*.227027;
        c += (Read(uv+d*1.384615)+Read(uv-d*1.384615))*.316216;
        c += (Read(uv+d*3.230769)+Read(uv-d*3.230769))*.070270;
        return float4(c,1);
    }
    if (immersion > 0) {
        float2 phase = uv.yx*float2(25,18) + waterTime*float2(1.7,-1.3);
        float2 ripple = sin(phase + .65*sin(phase.yx*1.6)) + .32*sin(phase*2.7);
        uv = saturate(uv + immersion*ripple*float2(.003,.004));
    }
    float3 c = Read(uv);
    if (fxaaEnabled > 0) c = Fxaa(uv,c);
    if (bloomAmount > 0)
        c += bloom.SampleLevel(linearSampler,saturate(uv),0).rgb*bloomAmount*(1-.55*c);
    if (gradeEnabled > 0) {
        // 線形色空間で明部を圧縮し、暗部を緩やかに立ち上げる。
        float3 x = c*c*exposure;
        float3 film = (x*(2.51*x+.03))/(x*(2.43*x+.59)+.14);
        c = lerp(c,sqrt(saturate(film)),.34);
        float l = Luma(c);
        c = lerp(l.xxx,c,saturation);
        c += lerp(float3(-.008,.003,.017),float3(.014,.005,-.008),l)*4*l*(1-l);
    }
    if (immersion > 0) {
        float3 blue = c*float3(.39,.77,.91) + float3(.012,.115,.21)*(1.1-.45*uv.y);
        c = lerp(c,blue,immersion);
    }
    return float4(saturate(c),1);
}
