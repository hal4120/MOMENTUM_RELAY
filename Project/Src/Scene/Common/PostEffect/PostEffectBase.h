#pragma once

#include "../../../pch.h"
#include "../../../Manager/Shader/ShaderTypeDefine.h"
#include <string>
#include <type_traits>

// シーンが所有する全画面エフェクト。共有のシェーダー本体は解放しない。
class PostEffectBase
{
public:
    virtual ~PostEffectBase();
    PostEffectBase(const PostEffectBase&) = delete;
    PostEffectBase& operator=(const PostEffectBase&) = delete;

    bool Init();
    void Release();
    virtual void Update() {}
    virtual bool IsFinished() const { return false; }

    // 失敗時は呼び出し側で入力画面をそのまま次の処理に渡す。
    bool Apply(int src, int dst);
    static bool DrawFullScreenPolygon();

protected:
    explicit PostEffectBase(PIXEL_SHADER_TYPE type, const char* image = "", int bytes = 0);
    virtual void OnInit() {}

private:
    virtual const void* ParameterData() const { return nullptr; }

    const PIXEL_SHADER_TYPE type;
    const std::string imagePath;
    const int byteSize;
    int shader = -1;
    int buffer = -1;
    int image = -1;
};

// HLSL の b0 と同じ順番で値を並べる。パディングも含めてゼロで初期化する。
template<class T>
class ParameterPostEffect : public PostEffectBase
{
    static_assert(std::is_trivially_copyable_v<T> && std::is_standard_layout_v<T>);
    static_assert(sizeof(T) % 16 == 0);

protected:
    explicit ParameterPostEffect(PIXEL_SHADER_TYPE type, const char* image = "")
        : PostEffectBase(type, image, sizeof(T)) {}
    T parameters{};

private:
    const void* ParameterData() const final { return &parameters; }
};
