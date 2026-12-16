#include "MomentumArrowShader.h"

#include "../../../pch.h"
#include "../../../Manager/Shader/ShaderResourceManager.h"

namespace { constexpr int BUFFER_REGISTER = 4; }

void MomentumArrowShader::Init()
{
    auto& shaders = ShaderResourceManager::GetIns();
    shaders.CreateVertexShader(VERTEX_SHADER_TYPE::MomentumArrow);
    shaders.CreatePixelShader(PIXEL_SHADER_TYPE::MomentumArrow);
    vertexShaderHandle = shaders.GetVertexShader(VERTEX_SHADER_TYPE::MomentumArrow);
    pixelShaderHandle = shaders.GetPixelShader(PIXEL_SHADER_TYPE::MomentumArrow);
    constantBuffer = CreateShaderConstantBuffer(sizeof(Parameters));
}

bool MomentumArrowShader::IsReady() const
{
    return constantBuffer >= 0 && vertexShaderHandle >= 0 && pixelShaderHandle >= 0;
}

void MomentumArrowShader::SetParameters(float strength, float elapsedSeconds, float motionCycle, bool isHalo)
{
    parameters.strength = strength;
    parameters.elapsed = elapsedSeconds;
    parameters.motionCycle = motionCycle;
    parameters.halo = isHalo ? 1.0f : 0.0f;
}

void MomentumArrowShader::Apply()
{
    auto* buffer = static_cast<Parameters*>(GetBufferShaderConstantBuffer(constantBuffer));
    *buffer = parameters;
    UpdateShaderConstantBuffer(constantBuffer);
    ShaderBase::Apply();
    SetShaderConstantBuffer(constantBuffer, DX_SHADERTYPE_PIXEL, BUFFER_REGISTER);
}

void MomentumArrowShader::ResetApply()
{
    SetShaderConstantBuffer(-1, DX_SHADERTYPE_PIXEL, BUFFER_REGISTER);
    ShaderBase::ResetApply();
}

void MomentumArrowShader::Release()
{
    if (constantBuffer >= 0) {
        DeleteShaderConstantBuffer(constantBuffer);
        constantBuffer = -1;
    }
    ShaderBase::Release();
}
