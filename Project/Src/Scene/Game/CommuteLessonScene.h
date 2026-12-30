#pragma once
#include "../SceneBase.h"
#include <vector>

// 実演中のみ下のシーンを止める。前後のコマのセリフは GameScene で描く。
class CommuteLessonScene final : public SceneBase
{
  public:
    enum class Page
    {
        Take,
        Give,
        Boost
    };
    static const char* Goal(Page page);
    static void DrawKomaLine(const char* message, int lift = 0);
    explicit CommuteLessonScene(Page page) : page(page) {}

  private:
    bool IsUseLoadingScreen() const override { return false; }
    bool IsUiOverlay() const override { return true; }
    bool IsLowerSceneDraw() const override { return backdrop < 0; }
    bool IsLowerSceneUpdate() const override { return false; }
    bool UseCollisionManager() const override { return false; }
    void SubPostInit() override;
    void SubPostUpdate() override;
    void SubUiDraw() override;
    void SubPreRelease() override;
    bool DrawClip(int x, int y, int frame);
    // 無音のMotion JPEGを1本だけ保持し、表示フレームだけを展開する。
    std::vector<unsigned char> movie;
    std::vector<int> offsets;
    int image = -1, current = -1, backdrop = -1;
    Page page;
    unsigned long long start = 0, videoTick = 0;
};
