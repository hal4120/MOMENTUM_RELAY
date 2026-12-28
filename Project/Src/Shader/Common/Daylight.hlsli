// GameScene の DaylightParams と変数の並びとサイズを合わせる。
#ifndef DAYLIGHT_DAYLIGHT_HLSLI
#define DAYLIGHT_DAYLIGHT_HLSLI

#define DEFAULT_DAYLIGHT
#include "VertexToPixelHeader.hlsli"
#define PS_INPUT VertexToPixelLit
#include "Pixel/PixelShader3DHeader.hlsli"

cbuffer Daylight : register(b5)
{
    row_major float4x4 sunVP;
    float3 toSun;
    float materialMode; // 0 従来描画、1 街、2 キャラクター、2～3 OP補助光
    float3 eye;
    float debugView;
    float4 shadow; // 解像度、深度バイアス、法線方向の補正量、影の濃さ
    row_major float4x4 farVP;
    row_major float4x4 cameraVP;
    float3 water; // 時刻、画面幅、画面高さ
    float farResolution;
    float4 atmosphere; // 霧の開始距離、終了距離、濃さ、彩度
    float4 komaLight;  // コマの位置と点灯率
};

#endif
