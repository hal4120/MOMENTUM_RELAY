#include "GroundMotionController.h"

#include <algorithm>
#include <cmath>
#include "../../../Manager/TimeScale/TimeScale.h"

#pragma region 移動制御

// 入力のないステートも含めて、毎フレーム水平速度を減衰させる。
void GroundMotionController::Update(float timeScale)
{
    const bool steering = steeringThisFrame;
    steeringThisFrame = false;
    wallNormal = Vector3(0.0f);
    if (!physicsBody || physicsBody->IsFrozen() || timeScale <= 0.0f) return;
    if (physicsBody->GetMode() != PhysicsBody::MotionMode::Character) return;

    Vector3 velocity = physicsBody->GetVelocity();
    const float speed = std::sqrt(velocity.x * velocity.x + velocity.z * velocity.z);
    if (speed <= 0.0f) return;

    // 接地情報は前回の衝突判定結果。Y方向の速度は変更しない。
    // 高速時は着地した瞬間に通常の地上減速を掛けない。入力を離すと滑走して止まる。
    float resistance = IsGrounded() ? groundDrag : airDrag;
    if (speed > momentumThreshold) {
        resistance = IsGrounded() && !steering ? momentumReleaseDeceleration : 0.04f;
    }
    const float drag = resistance * timeScale;
    const float remaining = speed - drag;
    const float ratio = remaining > 0.0f ? remaining / speed : 0.0f;

    velocity.x *= ratio;
    velocity.z *= ratio;
    physicsBody->SetVelocity(velocity);
}


// 移動入力に応じて水平方向の速度を更新
void GroundMotionController::ApplyInput(const Vector3& inputDirection, float timeScale)
{
    if (!physicsBody) return;
    PhysicsBody& body = *physicsBody;
    // 物理停止中・時間停止中は処理しない
    if (body.IsFrozen() || timeScale <= 0.0f) return;

    // 現在速度を取得
    Vector3 v = body.GetVelocity();

    // 水平方向の速度を取得
    Vector3 horizontal(v.x, 0.0f, v.z);

    // 入力方向からY成分を除外
    Vector3 input(
        inputDirection.x,
        0.0f,
        inputDirection.z
    );

    // 入力方向の長さを取得
    const float inputLength = input.Length();

    // 入力方向の長さを最大1.0fに制限
    if (inputLength > 1.0f)
    {
        input *= (1.0f / inputLength);
    }

    // 現在の水平移動速度を取得
    const float speed = horizontal.Length();

    // 高速移動中か判定
    const float accel = (IsGrounded() ? groundAcceleration : airAcceleration) * timeScale;
    if (speed > momentumThreshold)
    {
        // 衝突解決で壁に垂直な速度は消える。次の入力で再び壁へ向かわないようにする。
        const float inward = input.Dot(wallNormal);
        if (inward < 0.0f) input -= wallNormal * inward;
        steeringThisFrame = input.LengthSq() > 0.0001f;
        const Vector3 forward = horizontal / speed;
        const float along = forward.Dot(input);
        // 横入力では速度の大きさを保ったまま旋回。逆入力のときだけ強く制動する。
        const Vector3 lateral = input - forward * along;
        const float turn = momentumSteering * (IsGrounded() ? 1.0f : 0.72f) * timeScale;
        const float brake = (std::max)(0.0f, -along - 0.2f) * accel * 1.5f;
        horizontal = (forward + lateral * turn).Normalized() * (std::max)(0.0f, speed - brake);
    }
    else
    {
        const Vector3 target = input * moveSpeed;

        // 現在速度から目標速度への差を計算
        Vector3 delta = target - horizontal;

        // 速度差の大きさを取得
        const float len = delta.Length();

        // 1フレームあたりの加速度に制限
        if (len > accel && len > 0.0001f)
        {
            delta *= (accel / len);
        }

        // 目標速度へ向けて加減速
        horizontal += delta;
    }

    // 入力方向へキャラクターの向きを補間
    if (transform && input.LengthSq() > 0.0001f) {
        const float angle = atan2f(input.x, input.z);
        transform->SetRotation(Quaternion::Slerp(
            transform->rotation, Quaternion::FromRotationY(angle),
            0.25f * timeScale));
    }

    // 水平方向の速度を反映
    v.x = horizontal.x;
    v.z = horizontal.z;

    // 更新した速度を設定
    body.SetVelocity(v);
}

// 回避時の瞬間的な加速（通常の移動入力とは独立）
void GroundMotionController::ApplyRollingImpulse(const Vector3& impulse)
{
    if (!physicsBody || physicsBody->IsFrozen()) return;
    const float timeScale = TimeScale::Get();
    if (timeScale <= 0.0f) return;

    // 接地中だけ上方向の速度も付与する。空中では水平成分のみ。
    const float lift = IsGrounded() ? impulse.y : 0.0f;
    physicsBody->AddVelocity(Vector3(impulse.x, lift, impulse.z) * timeScale);
}

// 上昇・落下の速さに左右されず、水平速度で滑走を判定する。
bool GroundMotionController::HasMomentum() const
{
    if (!physicsBody) return false;
    const auto& v = physicsBody->GetVelocity();
    return v.x * v.x + v.z * v.z > momentumThreshold * momentumThreshold;
}

bool GroundMotionController::TryJump()
{
    if (!physicsBody) return false;
    PhysicsBody& body = *physicsBody;
    // 非接地・物理停止中はジャンプしない
    if (!IsGrounded() || body.IsFrozen()) return false;

    // 現在速度を取得
    Vector3 v = body.GetVelocity();

    // 上方向の速度をジャンプ速度に変更
    v.y = (std::max)(v.y, jumpSpeed);

    // 更新した速度を設定
    body.SetVelocity(v);

    // ジャンプ成功
    return true;
}

#pragma endregion
