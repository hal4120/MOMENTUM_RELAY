#include "EffectBase.h"

#include <cmath>
#include <stdexcept>

#include "../../../Manager/TimeScale/TimeScale.h"

EffectBase::EffectBase(float durationSeconds) :
    durationSeconds(durationSeconds), elapsedSeconds(0.0f), finished(true)
{
    if (!std::isfinite(durationSeconds) || durationSeconds < 0.0f) {
        throw std::invalid_argument("Effect duration must be finite and nonnegative (zero means unlimited)");
    }
    SetColliderMobility(COLLIDER_MOBILITY::Static);
    SetContactResponseEnabled(false);
    SetDrawType(ACTOR_DRAW_TYPE::Alpha);
    SetIsDraw(false);
}

void EffectBase::BaseInit(void)
{
    // Initは下準備だけにする。初期化前にPlay/Restartした場合だけ開始要求を引き継ぐ。
    if (finished) { SetIsDraw(false); }
    else { Restart(); }
}

void EffectBase::Update(void)
{
    if (!finished) { ActorBase::Update(); }
}

void EffectBase::BaseUpdate(void)
{
    elapsedSeconds += (1.0f / 60.0f) * TimeScale::Get();
    // 無期限の場合も時間は進め、ノイズなどのアニメーションを継続する。
    if (!IsInfinite() && elapsedSeconds >= durationSeconds) {
        // 終了時は寿命の値で止め、再生を開始するまで0へ戻さない。
        // Stopの派生処理が終了時の時刻を使えるよう、ここでは0へ戻さない。
        elapsedSeconds = durationSeconds;
        Stop();
    }
}

void EffectBase::Play(void)
{
    // 時間を戻さず再生状態にする。新しく発生させる場合はRestartを使う。
    finished = false;
    SetIsDraw(true);
}

void EffectBase::Restart(void)
{
    elapsedSeconds = 0.0f;
    Play();
}

void EffectBase::Stop(void)
{
    finished = true;
    SetIsDraw(false);
}

void EffectBase::DrawEffectMesh(Blend blend, const VERTEX3DSHADER* vertices, int vertexCount,
    const unsigned short* indices, int triangleCount, int texture)
{
    if (!vertices || !indices || vertexCount <= 0 || triangleCount <= 0) return;

    int previousBlend = 0, previousValue = 0;
    GetDrawBlendMode(&previousBlend, &previousValue);
    const int culling = GetUseBackCulling();
    SetDrawBlendMode(blend == Blend::Alpha ? DX_BLENDMODE_PMA_ALPHA : DX_BLENDMODE_PMA_ADD, 255);
    SetUseBackCulling(DX_CULLING_NONE);

    // 壁の裏では隠し、透明な部分が後続の描画を遮らないようにする。
    SetUseZBuffer3D(true);
    SetWriteZBuffer3D(false);

    // 勢いの矢印で発生したアクセス違反を防ぐため、直前のモデルの参照を解除する。
    constexpr int textureSlotCount = 16;
    for (int slot = 0; slot < textureSlotCount; ++slot) {
        SetUseTextureToShader(slot, -1);
    }
    if (texture >= 0) SetUseTextureToShader(0, texture);
    DrawPolygonIndexed3DToShader(vertices, vertexCount, indices, triangleCount);
    if (texture >= 0) SetUseTextureToShader(0, -1);

    // シーンの標準設定では深度書き込みが有効。
    SetWriteZBuffer3D(true);
    SetUseBackCulling(culling);
    SetDrawBlendMode(previousBlend, previousValue);
}
