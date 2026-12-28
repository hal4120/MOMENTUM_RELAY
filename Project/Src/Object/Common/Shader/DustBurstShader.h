#pragma once
#include "EffectShaderBase.h"
#include "../../../Common/Vector3.h"

struct DustBurstParameters {
    float elapsed, opacity, seed, padding;
    float colorR, colorG, colorB, clearProgress;
    float originX, originY, originZ, radius;
};
static_assert(sizeof(DustBurstParameters) == 48);

// 共有の土埃VS/PSと、個別の48バイト定数バッファを扱う。
class DustBurstShader : public EffectShader<DustBurstParameters>
{
public:
    DustBurstShader();
    /// <summary>次の描画に使う時間・色・消滅位置を設定する。</summary>
    /// <param name="elapsed">経過時間（秒）。</param>
    /// <param name="opacity">不透明度（0～1）。</param>
    /// <param name="seed">模様を決める値。</param>
    /// <param name="color">煙の色（0xRRGGBB）。</param>
    /// <param name="clearProgress">消滅位置。-1なら通常表示、0～1で中心から外側へ消す。</param>
    /// <param name="origin">土埃の中心座標。</param>
    /// <param name="radius">高さによる板の張り出しを含めた、消滅距離の基準。</param>
    void SetParameters(float elapsed, float opacity, float seed, unsigned int color,
                       float clearProgress, const Vector3& origin, float radius);
};
