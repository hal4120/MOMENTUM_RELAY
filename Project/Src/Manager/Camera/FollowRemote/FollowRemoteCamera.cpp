#include "FollowRemoteCamera.h"

#include "../../../Utility/Utility.h"

#include "../../../Application/Application.h"

#include "../../Input/InputManager.h"
#include "../../Collision/CollisionManager.h"
#include "../../TimeScale/TimeScale.h"

FollowRemoteCamera::FollowRemoteCamera(
	const Vector3* targetPos,
	const Vector3& cameraOffset,
	const Vector3& lookAtOffset,
	float ROT_POWER,
	const Vector3& angle,
	float fov
) :
	CameraBase(Vector3(), Vector3(), fov),

	targetPos(targetPos),

	cameraOffset(cameraOffset),

	lookAtOffset(lookAtOffset),
	lookAtPos(),

	ROT_POWER(ROT_POWER),

	controlAngle(angle)
{
	// 現在の追従対象の座標と角度情報から自身(カメラ)の座標を算出する
	pos = *targetPos + cameraOffset.TransMat(MatrixAllMultXY({ Vector3::XYonly(controlAngle.x,controlAngle.y) }));
	lookAtPos = *targetPos + lookAtOffset.TransMat(MatrixAllMultXY({ Vector3::XYonly(controlAngle.x, controlAngle.y) }));

	// 角度
	this->rotation = CalcCameraRotation(pos, lookAtPos);

	// カメラ回転が有効だったらマウスを固定しておく
	if (ROT_POWER != 0.0f) { Input::GetIns().SetMouseFixed(true); }
}

void FollowRemoteCamera::NormalUpdate(void)
{
	UpdateFollow(GetTimeScale());
}

void FollowRemoteCamera::UpdateFollow(float timeScale)
{
	// 追従対象が設定されていなかったら処理をしない(安全)
	if (targetPos == nullptr) { return; }

	UpdateControlAngle(controlAngle, timeScale);

	// 現在の追従対象の座標と角度情報から自身(カメラ)の座標を算出する
	const MATRIX orbit = MatrixAllMultXY({ Vector3::XYonly(controlAngle.x, controlAngle.y) });
	const float followRate = GetSmoothCameraMoveRate() * timeScale;
	pos += (*targetPos + cameraOffset.TransMat(orbit) - pos) * followRate;
	lookAtPos += (*targetPos + lookAtOffset.TransMat(orbit) - lookAtPos) * followRate;

	// 壁に当たったフレームでカメラを寄せ、壁がなくなったら通常の追従補間で戻す。
	if (stageCollision) {
		const Vector3 offset = pos - *targetPos;
		const float distance = offset.Length();
		if (distance > 0.0f) {
			const Vector3 direction = offset / distance;
			constexpr float wallClearance = 25.0f;
			const RaycastHit hit = stageCollision->RaycastStage(*targetPos, direction, distance + wallClearance);
			if (hit.IsHit()) {
				const float safeDistance = (std::max)(0.0f, hit.distance - wallClearance);
				if (safeDistance < distance) { pos = *targetPos + direction * safeDistance; }
			}
		}
	}

	if ((lookAtPos - pos).LengthSq() < 0.0001f) { return; }

	// 角度
	rotation = CalcCameraRotation(pos, lookAtPos);
}

bool FollowRemoteCamera::UpdateControlAngle(Vector3& angle, float timeScale) const
{
	Vector3 input;
	if (!RotationInput(input)) { return false; }

	angle += input * (ROT_POWER * timeScale);
	if (angle.y <= 0.0f) { angle.y += DX_TWO_PI_F; }
	if (angle.y >= DX_TWO_PI_F) { angle.y -= DX_TWO_PI_F; }
	if (angle.x < Deg2Rad(-85.0f)) { angle.x = Deg2Rad(-85.0f); }
	if (angle.x > Deg2Rad(85.0f)) { angle.x = Deg2Rad(85.0f); }
	return true;
}

void FollowRemoteCamera::SubRelease(void)
{
	// 生成時固定したマウスを戻す
	Input::GetIns().SetMouseFixed(false);
}

void FollowRemoteCamera::SnapBehind(float yaw)
{
    controlAngle = Vector3(.19f, yaw, 0.0f);
    const MATRIX orbit = MatrixAllMultXY({Vector3::XYonly(controlAngle.x, controlAngle.y)});
    pos = *targetPos + cameraOffset.TransMat(orbit);
    lookAtPos = *targetPos + lookAtOffset.TransMat(orbit);
    rotation = CalcCameraRotation(pos, lookAtPos);
    Apply();
}
