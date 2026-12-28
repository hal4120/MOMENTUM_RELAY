#include "ExplosionActor.h"

#include <cmath>
#include <stdexcept>

#include "../Shader/ExplosionShader.h"

ExplosionActor::ExplosionActor(const Vector3& position, float radius,
    float durationSeconds, float intensity, float seed, unsigned int color) :
    EffectBase(durationSeconds), radius(radius), intensity(intensity), seed(seed),
    color(color & 0xffffff),
    explosionShader(nullptr)
{
    if (!std::isfinite(radius) || radius <= 0.0f ||
        !std::isfinite(intensity) || intensity < 0.0f || !std::isfinite(seed)) {
        throw std::invalid_argument("Invalid purple explosion parameters");
    }
    SetPos(position);
}

void ExplosionActor::DefaultCreateShader(void)
{
    explosionShader = new ExplosionShader(GetDurationSeconds(), intensity, seed, color);
    CreateShader(explosionShader);
}

void ExplosionActor::Draw(void)
{
    if (!GetIsDraw() || IsFinished() || explosionShader == nullptr) { return; }
    explosionShader->SetElapsedSeconds(GetElapsedSeconds());
    // 色はアクターごとに保持する。共有シェーダーを使う別の爆発には影響しない。
    explosionShader->SetColor(color);
    ActorBase::Draw();
}

void ExplosionActor::SubDraw(void)
{
    // 向きは頂点シェーダーのカメラ座標上で決める。
    // CPUでは全頂点に中心座標を渡し、su/svに中心からの左右・上下の距離を渡す。
    // 親の回転や、中心からカメラ位置への斜め方向で板が傾かないようにする。
    const float corners[4][2] = {{-1, 1}, {1, 1}, {-1, -1}, {1, -1}};
    VERTEX3DSHADER vertices[4]{};
    for (int i = 0; i < 4; ++i) {
        vertices[i].pos = trans.pos.ToVECTOR();
        vertices[i].norm = VGet(0.0f, 0.0f, -1.0f); // このシェーダーでは法線を使わない。
        vertices[i].su = corners[i][0] * radius;
        vertices[i].sv = corners[i][1] * radius;
        vertices[i].dif = GetColorU8(255, 255, 255, 255);
        vertices[i].u = (corners[i][0] + 1.0f) * 0.5f;
        vertices[i].v = (1.0f - corners[i][1]) * 0.5f;
    }
    const unsigned short indices[6] = {0, 1, 2, 1, 3, 2};

    // 半透明描画パスの設定を保持し、このエフェクトの描画後に戻す。
    DrawEffectMesh(Blend::Additive, vertices, 4, indices, 2);
}

void ExplosionActor::SubRelease(void)
{
    explosionShader = nullptr;
}
