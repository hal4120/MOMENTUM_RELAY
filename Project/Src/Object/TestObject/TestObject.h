#pragma once

#include "../Common/MomentumActorBase/MomentumActorBase.h"

class TestObject : public MomentumActorBase
{
public:
	TestObject(const Vector3& initPos,const Vector3& MOVE_POWER);
	~TestObject()override = default;

	// ƒ[ƒh
	void Load(void)override;

private:

	// ’Ç‰ÁXV
	void SubUpdate(void)override;

	void SubRelease(void)override;

	// ”h¶æ’Ç‰ÁÚ’n
	void SubOnPushed(COLLIDER_TAG ownTag, const ColliderBase& other, const Vector3& pushVec)override;

	// ¨‚¢‚ğ’D‚í‚ê‚Ä‚¢‚éó‘Ô
	bool velocityGreed;

	// ˆÚ“®—Ê‰ÁZŠÔŠu
	const unsigned short MOVE_INTERVAL = 200;
	unsigned short intervalCounter;
	signed char reverse;

	// ˆÚ“®—Ê
	const Vector3 MOVE_POWER;


	static int modelHandleOriginal;
};