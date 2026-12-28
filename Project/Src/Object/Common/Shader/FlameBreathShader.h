#pragma once

#include "EffectShaderBase.h"

// PSのb4。HLSLと同じ順番で、16バイトを2組にして配置する。
struct FlameBreathParameters
{
    float elapsedSeconds;
    float durationSeconds;
    float intensity;
    float flowSpeed;
    float colorR;
    float colorG;
    float colorB;
    float seed;
};
static_assert(sizeof(FlameBreathParameters) == 32);

// ShaderResourceManagerの共有VS/PSを使用する、ブレス用のシェーダー制御。
class FlameBreathShader : public EffectShader<FlameBreathParameters>
{
public:
    FlameBreathShader();

    /// <summary>
    /// 次の描画に使うブレス固有の値をまとめて設定する。
    /// </summary>
    /// <remarks>時間・設定はアクターから受け取り、このインスタンスの定数バッファにだけ反映する。</remarks>
    /// <param name="elapsedSeconds">再生開始からの経過時間（秒）。</param>
    /// <param name="durationSeconds">寿命（秒）。0.0fなら停止するまで無期限。</param>
    /// <param name="intensity">発光の強さ（0以上）。1.0fが基準、2.0fで明るく、0.0fで発光なし。</param>
    /// <param name="flowSpeed">炎の模様が先端へ流れる速さ（0以上）。0.0fで模様の移動を止める。</param>
    /// <param name="color">0xRRGGBB形式の色。例: 0xff7020は橙、0x00aaffは青。</param>
    /// <param name="seed">炎の模様を決める有限の値。同じ値なら同じ模様になる。</param>
    void SetParameters(float elapsedSeconds, float durationSeconds, float intensity,
                       float flowSpeed, unsigned int color, float seed);
};
