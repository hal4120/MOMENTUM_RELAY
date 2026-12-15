#include "MomentumActorBase.h"

#include "../PhysicsBody/PhysicsBody.h"
#include "../Shader/RimLightShader.h"

Vector3 MomentumActorBase::VelSteal(void)
{
	PhysicsBody* body = GetPhysicsBody();
	return body ? body->StealVelocity() : Vector3(0.0f);
}

void MomentumActorBase::VelGive(const Vector3& vel)
{
	if (PhysicsBody* body = GetPhysicsBody()) { body->GiveVelocity(vel); }
}

void MomentumActorBase::OnTargeted()
{
	CreateShader(new RimLightShader(SHADER_VERTEX_TYPE::Frame1));
}

void MomentumActorBase::OnUntargeted()
{
	DefaultCreateShader();
}
