#pragma once

#include "ShaderBase.h"
#include "../../../Manager/Shader/ShaderTypeDefine.h"
#include <type_traits>

// VS・PS は共有し、定数バッファだけをエフェクトごとに所有する。
class EffectShaderBase : public ShaderBase
{
public:
    enum class Stage { Pixel, VertexAndPixel };

    ~EffectShaderBase() override { Release(); }
    EffectShaderBase(const EffectShaderBase&) = delete;
    EffectShaderBase& operator=(const EffectShaderBase&) = delete;

    void Init() override;
    void ResetApply() final;
    void Release() final;
    bool IsReady() const;

protected:
    EffectShaderBase(VERTEX_SHADER_TYPE vs, PIXEL_SHADER_TYPE ps, int size, Stage stage);
    bool TryInit();
    void ApplyParameters(const void* data);

private:
    void BindBuffer(int handle) const;

    const VERTEX_SHADER_TYPE vertexType;
    const PIXEL_SHADER_TYPE pixelType;
    const int byteSize;
    const Stage stage;
    int buffer = -1;
};

// HLSL の b4 と同じ順序・サイズでデータを定義する。
template<class Parameters>
class EffectShader : public EffectShaderBase
{
    static_assert(std::is_trivially_copyable_v<Parameters>);
    static_assert(sizeof(Parameters) % 16 == 0);

public:
    EffectShader(VERTEX_SHADER_TYPE vs, PIXEL_SHADER_TYPE ps, Stage stage = Stage::Pixel)
        : EffectShaderBase(vs, ps, sizeof(Parameters), stage) {}

    void Apply() final { ApplyParameters(&parameters); }

protected:
    Parameters parameters{};
};
