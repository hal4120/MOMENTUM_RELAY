#pragma once

#include "CameraEventBase.h"
#include "../FollowRemote/FollowRemoteCamera.h"

class MomentumFocusCameraEvent final : public CameraEventBase
{
public:
	explicit MomentumFocusCameraEvent(FollowRemoteCamera& camera) : followCamera(camera) {}

	void Start(CameraBase& camera) override
	{
		fixedPosition = camera.GetPos();
		angle = camera.GetRotation().ToEulerXZY();
	}

	void Update(CameraBase& camera) override
	{
		camera.SetPos(fixedPosition);
		if (followCamera.UpdateControlAngle(angle, 1.0f)) {
			camera.SetAngle(angle);
		}
	}

	bool IsEnd() const override { return false; }

private:
	FollowRemoteCamera& followCamera;
	Vector3 fixedPosition;
	Vector3 angle;
};
