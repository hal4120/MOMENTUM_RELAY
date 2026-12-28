// 水面と遮蔽計算で距離を比較できるよう、投影前の奥行きを保存する。
#include "../Common/Daylight.hlsli"

float4 main(PS_INPUT i) : SV_TARGET
{
    return float4(i.vwPos.z,0,0,1);
}
