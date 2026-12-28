#include "PostEffectBase.h"
#include "../../../Manager/Shader/ShaderResourceManager.h"
#include <cstring>

PostEffectBase::PostEffectBase(PIXEL_SHADER_TYPE type, const char* image, int bytes)
    : type(type), imagePath(image), byteSize(bytes) {}

PostEffectBase::~PostEffectBase()
{
    Release();
}

bool PostEffectBase::Init()
{
    if (shader >= 0) return true;
    auto& manager = ShaderResourceManager::GetIns();
    manager.CreatePixelShader(type);
    shader = manager.GetPixelShader(type);
    if (shader < 0) return false;

    if (byteSize) buffer = CreateShaderConstantBuffer(byteSize);
    if (!imagePath.empty()) image = LoadGraph(imagePath.c_str());
    if ((byteSize && buffer < 0) || (!imagePath.empty() && image < 0)) {
        Release();
        return false;
    }
    OnInit();
    return true;
}

void PostEffectBase::Release()
{
    if (buffer >= 0) DeleteShaderConstantBuffer(buffer);
    if (image >= 0) DeleteGraph(image);
    buffer = image = shader = -1;
}

bool PostEffectBase::Apply(int src, int dst)
{
    if (shader < 0 || src < 0 || dst < 0 || src == dst) return false;
    if (buffer >= 0) {
        void* target = GetBufferShaderConstantBuffer(buffer);
        const void* data = ParameterData();
        if (!target || !data) return false;
        std::memcpy(target, data, byteSize);
        if (UpdateShaderConstantBuffer(buffer) < 0) return false;
    }

    if (SetDrawScreen(dst) < 0) return false;
    // t0 は直前の画面、t1 は文字などの補助画像。途中で失敗しても設定を解除する。
    const bool drawn = ClearDrawScreen() >= 0
        && SetUseTextureToShader(0, src) >= 0
        && SetUseTextureToShader(1, image) >= 0
        && SetUsePixelShader(shader) >= 0
        && (buffer < 0 || SetShaderConstantBuffer(buffer, DX_SHADERTYPE_PIXEL, 0) >= 0)
        && DrawFullScreenPolygon();

    if (buffer >= 0) SetShaderConstantBuffer(-1, DX_SHADERTYPE_PIXEL, 0);
    SetUsePixelShader(-1);
    SetUseTextureToShader(1, -1);
    SetUseTextureToShader(0, -1);
    return drawn;
}

bool PostEffectBase::DrawFullScreenPolygon()
{
    int width = 0, height = 0;
    GetDrawScreenSize(&width, &height);
    if (width <= 0 || height <= 0) return false;

    // 左上、右上、左下、右下の順に画面と同じ大きさの板を作る。
    VERTEX2DSHADER vertices[4]{};
    for (int i = 0; i < 4; ++i) {
        auto& v = vertices[i];
        v.u = static_cast<float>(i % 2);
        v.v = static_cast<float>(i / 2);
        v.pos.x = v.u * width;
        v.pos.y = v.v * height;
        v.rhw = 1.0f;
        v.dif = GetColorU8(255, 255, 255, 255);
    }
    const unsigned short indices[] = {0, 1, 2, 1, 3, 2};
    return DrawPolygonIndexed2DToShader(vertices, 4, indices, 2) >= 0;
}
