#include "MomentumArrowShader.h"

#include <algorithm>
#include <cmath>

#include "../Transform/Transform.h"
#include "../../../Manager/Shader/ShaderResourceManager.h"

namespace
{
    constexpr int BUFFER_REGISTER = 4;
    constexpr float LOW_SPEED = 2.0f;
    constexpr float HIGH_SPEED = 24.0f;
    constexpr float BOB_PERIOD_SECONDS = 0.9f;
    constexpr float BOB_TRAVEL_RATIO = 0.18f;

    struct ArrowParameters
    {
        float strength;
        float elapsed;
        float tailX;
        float inverseLength;
    };
}

void MomentumArrowShader::Init(int model)
{
    if (model < 0) { return; }

    if (MV1SetupReferenceMesh(model, -1, TRUE, TRUE) >= 0) {
        const auto mesh = MV1GetReferenceMesh(model, -1, TRUE, TRUE);
        if (mesh.VertexNum > 0) {
            tailX = mesh.MinPosition.x;
            const float length = mesh.MaxPosition.x - tailX;
            if (length > 0.001f) { inverseLength = 1.0f / length; }
        }
        MV1TerminateReferenceMesh(model, -1, TRUE, TRUE);
    }

    auto& shaders = ShaderResourceManager::GetIns();
    shaders.CreateVertexShader(VERTEX_SHADER_TYPE::MomentumArrow);
    shaders.CreatePixelShader(PIXEL_SHADER_TYPE::MomentumArrow);
    vertexShaderHandle = shaders.GetVertexShader(VERTEX_SHADER_TYPE::MomentumArrow);
    pixelShaderHandle = shaders.GetPixelShader(PIXEL_SHADER_TYPE::MomentumArrow);
    constantBuffer = CreateShaderConstantBuffer(sizeof(ArrowParameters));
    startTime = GetNowHiPerformanceCount();
}

void MomentumArrowShader::Draw(Transform& transform, float speed)
{
    const float elapsed = static_cast<float>(GetNowHiPerformanceCount() - startTime) * 0.000001f;
    Transform drawTransform = transform;
    if (inverseLength > 0.0f) {
        // Move forward and back to the anchor without passing behind it.
        const float cycle = 0.5f - 0.5f * std::cos(elapsed * DX_TWO_PI_F / BOB_PERIOD_SECONDS);
        const float distance = transform.scale.x / inverseLength * BOB_TRAVEL_RATIO * cycle;
        drawTransform.pos += transform.FinalRotation().Rotate(Vector3::Xonly(distance));
    }

    auto* parameters = constantBuffer >= 0
        ? static_cast<ArrowParameters*>(GetBufferShaderConstantBuffer(constantBuffer))
        : nullptr;
    if (!parameters || vertexShaderHandle < 0 || pixelShaderHandle < 0) {
        drawTransform.Draw();
        return;
    }

    *parameters = {
        std::clamp((speed - LOW_SPEED) / (HIGH_SPEED - LOW_SPEED), 0.0f, 1.0f),
        elapsed,
        tailX,
        inverseLength
    };
    UpdateShaderConstantBuffer(constantBuffer);
    SetShaderConstantBuffer(constantBuffer, DX_SHADERTYPE_PIXEL, BUFFER_REGISTER);
    Apply();
    drawTransform.Draw();
    ResetApply();
    SetShaderConstantBuffer(-1, DX_SHADERTYPE_PIXEL, BUFFER_REGISTER);
}

void MomentumArrowShader::Release()
{
    if (constantBuffer >= 0) {
        DeleteShaderConstantBuffer(constantBuffer);
        constantBuffer = -1;
    }
    ShaderBase::Release();
}
