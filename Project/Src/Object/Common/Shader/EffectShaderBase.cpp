#include "EffectShaderBase.h"
#include "../../../pch.h"
#include "../../../Manager/Shader/ShaderResourceManager.h"
#include <cstring>
#include <stdexcept>
#include <string>

EffectShaderBase::EffectShaderBase(VERTEX_SHADER_TYPE vs, PIXEL_SHADER_TYPE ps, int size, Stage stage)
    : vertexType(vs), pixelType(ps), byteSize(size), stage(stage) {}

bool EffectShaderBase::IsReady() const
{
    return buffer >= 0 && vertexShaderHandle >= 0 && pixelShaderHandle >= 0;
}

bool EffectShaderBase::TryInit()
{
    if (IsReady()) return true;
    auto& manager = ShaderResourceManager::GetIns();
    manager.CreateVertexShader(vertexType);
    manager.CreatePixelShader(pixelType);
    vertexShaderHandle = manager.GetVertexShader(vertexType);
    pixelShaderHandle = manager.GetPixelShader(pixelType);
    if (vertexShaderHandle >= 0 && pixelShaderHandle >= 0)
        buffer = CreateShaderConstantBuffer(byteSize);
    return IsReady();
}

void EffectShaderBase::Init()
{
    if (!TryInit()) {
        throw std::runtime_error("エフェクトの初期化失敗 VS=" + std::to_string(static_cast<int>(vertexType))
            + " PS=" + std::to_string(static_cast<int>(pixelType)));
    }
}

void EffectShaderBase::BindBuffer(int handle) const
{
    constexpr int slot = 4;
    if (stage == Stage::VertexAndPixel)
        SetShaderConstantBuffer(handle, DX_SHADERTYPE_VERTEX, slot);
    SetShaderConstantBuffer(handle, DX_SHADERTYPE_PIXEL, slot);
}

void EffectShaderBase::ApplyParameters(const void* data)
{
    void* destination = IsReady() ? GetBufferShaderConstantBuffer(buffer) : nullptr;
    if (!destination) throw std::runtime_error("エフェクトの定数バッファを取得できません");
    std::memcpy(destination, data, byteSize);
    if (UpdateShaderConstantBuffer(buffer) < 0)
        throw std::runtime_error("エフェクトの定数バッファを更新できません");
    ShaderBase::Apply();
    BindBuffer(buffer);
}

void EffectShaderBase::ResetApply()
{
    BindBuffer(-1);
    ShaderBase::ResetApply();
}

void EffectShaderBase::Release()
{
    if (buffer >= 0) {
        DeleteShaderConstantBuffer(buffer);
        buffer = -1;
    }
    ShaderBase::Release();
}
