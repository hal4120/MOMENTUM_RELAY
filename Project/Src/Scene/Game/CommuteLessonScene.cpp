#include "../../pch.h"
#include "CommuteLessonScene.h"
#include "../SceneManager.h"
#include "../../Application/Application.h"
#include "../../Common/WorkshopHud.h"
#include "../../Manager/Input/InputManager.h"
#include <algorithm>
#include <cmath>
#include <fstream>

namespace
{
using namespace WorkshopHud;
using Page = CommuteLessonScene::Page;
struct Lesson
{
    const char* title;
    const char* goal;
    const char* message;
    const char* movie;
    int first, press, release, frames;
};

constexpr Lesson pages[] = {{"勢いを奪う", "あの荷台を止めて、足場にして渡ろう！",
                             "集中中は、狙ったものが緑に光るよ。周りを見渡して、荷台が光ったらボタンを離そう！",
                             "Data/Lessons/Take.mjpg", 0, 36, 264, 450},
                            {"勢いを渡す", "あの台車で赤いレバーを押して、橋を下ろそう！",
                             "さっきの勢いを台車に渡そう。押したまま台車を狙って、緑に光ったら離してね。",
                             "Data/Lessons/Give.mjpg", 0, 36, 264, 450},
                            {"自分に勢いを使う", "今の勢いで、あの緑の踊り場まで飛ぼう！",
                             "押したまま飛ぶ向きを調整して、踊り場に向かって前進しながら離そう！",
                             "Data/Lessons/Boost.mjpg", 75, 93, 174, 300}};

void line(int x, int y, int u, int v, unsigned c, int w = 4)
{
    DrawLineAA(float(x), float(y), float(u), float(v), c, float(w));
}

// 映像と同じタイミングでボタンが沈み、離した瞬間に光が広がる。
void buttonArt(int cx, int top, bool pad, bool right, bool held, float flash)
{
    const int d = held ? 7 : 0;
    const int side = right ? 1 : -1;
    const unsigned active = held ? gold : mint;
    int bx = cx + side * 49, by = top + 72 + d;
    if (!pad)
    {
        rect(cx - 95, top + 10, 190, 281, 92, 0x061b23);
        rect(cx - 95, top, 190, 280, 92, paper);
        rect(cx - 89, top + 6, 178, 268, 86, teal);
        rect(cx - 84, top + 11, 168, 258, 82, ink);
        for (int sign : {-1, 1})
        {
            const int u = cx + sign * 43;
            const int dy = sign == side ? d : 0;
            const auto color = sign == side ? active : 0x48777a;
            disc(u, top + 74 + dy, 40, color);
            rect(u - 40, top + 73 + dy, 80, 59, 9, color);
            rect(cx + (sign > 0 ? 3 : -43), top + 17 + dy, 40, 109, 10, color);
        }
        rect(cx - 13, top + 47, 26, 66, 12, deep);
        rect(cx - 7, top + 55, 14, 44, 7, muted);
        for (int n = 0; n < 4; ++n)
            line(cx - 6, top + 63 + n * 8, cx + 6, top + 63 + n * 8, ink, 2);
        gear(cx, top + 207, teal, ink);
    }
    else
    {
        bx = cx - side * 83;
        by = top + 59 + d;
        for (int sign : {-1, 1})
        {
            const int u = cx + sign * 83;
            const bool on = sign == -side;
            const int y = top + 20 + (on ? d : 0);
            rect(u - 36, y, 72, 78, 19, on ? active : muted);
            center(u, y + 9, sign < 0 ? "LT" : "RT", ink, FontKinds::HudTitle);
            line(u, top + 140, cx + sign * 116, top + 235, paper, 72);
            disc(cx + sign * 116, top + 235, 36, paper);
        }
        rect(cx - 145, top + 83, 290, 119, 56, paper);
        rect(cx - 138, top + 90, 276, 101, 49, teal);
        for (int sign : {-1, 1})
        {
            disc(cx + sign * 78, top + 140, 31, deep);
            disc(cx + sign * 78, top + 140, 22, muted);
        }
        gear(cx, top + 140, gold, teal);
    }
    if (!pad)
    {
        disc(bx, by, 19, ink);
        DrawTriangle(bx - 10, by - 3, bx + 10, by - 3, bx, by + 8, active, TRUE);
    }
    if (flash >= 0 && flash < 1)
    {
        SetDrawBlendMode(DX_BLENDMODE_ALPHA, int(255 * (1 - flash)));
        DrawCircleAA(float(bx), float(by), 28 + 47 * flash, 48, gold, FALSE, 5);
        SetDrawBlendMode(DX_BLENDMODE_NOBLEND, 255);
    }
}
}

const char* CommuteLessonScene::Goal(Page page)
{
    return pages[int(page)].goal;
}

void CommuteLessonScene::SubPostInit()
{
    std::ifstream in(pages[int(page)].movie, std::ios::binary | std::ios::ate);
    if (in && in.tellg() > 0 && in.tellg() < 64 * 1024 * 1024)
    {
        movie.resize(size_t(in.tellg()));
        in.seekg(0);
        if (in.read(reinterpret_cast<char*>(movie.data()), movie.size()))
        {
            offsets.push_back(0);
            for (size_t i = 1; i < movie.size(); ++i)
                if (movie[i - 1] == 0xff && movie[i] == 0xd9) offsets.push_back(int(i + 1));
            if (offsets.size() != size_t(pages[int(page)].frames + 1) || offsets.back() != int(movie.size()))
                offsets.clear();
        }
    }
    start = 0;
}

bool CommuteLessonScene::DrawClip(int x, int y, int frame)
{
    if (offsets.empty()) return false;
    if (current != frame)
    {
        const auto* data = movie.data() + offsets[frame];
        const int size = offsets[frame + 1] - offsets[frame];
        if (image < 0)
            image = CreateGraphFromMem(data, size);
        else if (ReCreateGraphFromMem(data, size, image) < 0)
        {
            offsets.clear();
            return false;
        }
        if (image < 0)
        {
            offsets.clear();
            return false;
        }
        current = frame;
    }
    DrawGraph(x, y, image, FALSE);
    return true;
}

void CommuteLessonScene::SubPreRelease()
{
    if (backdrop >= 0) DeleteGraph(backdrop);
    backdrop = -1;
    if (image >= 0) DeleteGraph(image);
    image = -1;
}
void CommuteLessonScene::DrawKomaLine(const char* message, int lift)
{
    using namespace WorkshopHud;
    const int w = width(message, FontKinds::HudTitle) + 142;
    const int x = (App::SCREEN_SIZE_X - w) / 2, y = App::SCREEN_SIZE_Y - 168 - lift;
    const int u = x + 52, v = y + 50;
    face(x, y, w, 102, 32);
    // コマのゴーグルとランプを話者の目印にする。
    disc(u, v, 35, teal);
    disc(u, v, 28, paper);
    rect(u - 24, v - 23, 48, 14, 7, gold);
    rect(u - 31, v - 11, 62, 25, 12, deep);
    for (int d : {-1, 1})
    {
        disc(u + d * 14, v + 1, 9, teal);
        disc(u + d * 14, v + 1, 6, mint);
        disc(u + d * 14 - 2, v - 1, 2, paper);
    }
    disc(u, v + 21, 4, brass);
    label(x + 105, y + 16, "コマ", gold, FontKinds::HudBody);
    label(x + 105, y + 48, message, paper, FontKinds::HudTitle);
}

void CommuteLessonScene::SubPostUpdate()
{
    auto& input = Input::GetIns();
    const bool next =
        input.GetInfo(KEY_TYPE::PlayerMomentumSteal).down || input.GetInfo(KEY_TYPE::PlayerJump).down;
    if (next) SceneManager::GetIns().PopScene();
}

void CommuteLessonScene::SubUiDraw()
{
    using namespace WorkshopHud;
    WorkshopHud::Paint paint;
    const auto& lesson = pages[int(page)];
    const bool right = page == Page::Boost;
    const bool pad = Input::GetIns().LastInputKinds();
    // ポーズ中の街は最初の描画を保持し、以後は3Dと影の描画を休む。
    if (backdrop < 0)
    {
        const int w = App::SCREEN_SIZE_X, h = App::SCREEN_SIZE_Y;
        backdrop = MakeGraph(w, h);
        if (backdrop >= 0 && GetDrawScreenGraph(0, 0, w, h, backdrop, FALSE) < 0)
        {
            DeleteGraph(backdrop);
            backdrop = -1;
        }
    }
    else
        DrawGraph(0, 0, backdrop, FALSE);
    // 収録した60fpsを等速で再生。操作図も同じフレームで切り替える。
    const auto now = GetNowHiPerformanceCount();
    if (!start)
        start = now;
    else
    {
        // 60Hz付近の小さな描画時刻の揺れでは同じコマの反復と飛び越しを防ぐ。
        // １コマ以上遅れたときは実時間へ戻し、低速時にも音のない実演が長引かないようにする。
        const auto ticks = (now - start) * 60;
        ++videoTick;
        if (ticks + 1000000 < videoTick * 1000000 || ticks > (videoTick + 1) * 1000000)
            videoTick = (ticks + 500000) / 1000000;
    }
    const int elapsed = int(videoTick % (lesson.frames - lesson.first + 48));
    const int frame = (std::min)(lesson.frames - 1, lesson.first + elapsed);
    const float progress = std::clamp(float(frame - lesson.press) / (lesson.release - lesson.press), 0.f, 1.f);
    const bool held = frame >= lesson.press && frame < lesson.release;
    const int cx = App::SCREEN_SIZE_X / 2, x = cx - 644, y = App::SCREEN_SIZE_Y / 2 - 403;
    SetDrawBlendMode(DX_BLENDMODE_ALPHA, 175);
    DrawBox(0, 0, App::SCREEN_SIZE_X, App::SCREEN_SIZE_Y, deep, TRUE);
    SetDrawBlendMode(DX_BLENDMODE_NOBLEND, 255);
    face(x - 32, y, 1352, 806, 28);
    rect(x, y + 30, 202, 38, 18, gold);
    center(x + 101, y + 39, "コマの操作レッスン", ink);
    label(x + 226, y + 32, lesson.title, paper, FontKinds::HudNumber);
    label(x, y + 87, lesson.message, paper, FontKinds::HudTitle);
    rect(x - 5, y + 134, 906, 514, 12, deep);
    const bool playing = DrawClip(x, y + 139, frame);
    if (!playing)
    {
        center(x + 448, y + 343, lesson.title, gold, FontKinds::Default45);
        center(x + 448, y + 425, "押したまま狙って、離す", paper, FontKinds::HudTitle);
    }
    if (page == Page::Give)
    {
        // 左下の表示が「空」に切り替わる瞬間に、保持中の枠を消す。
        if (playing && frame < lesson.release)
        {
            DrawRoundRectAA(float(x + 6), float(y + 559), float(x + 149), float(y + 638), 14, 14, 8, gold, FALSE,
                            3.f);
            line(x + 77, y + 665, x + 77, y + 648, gold, 3);
            DrawTriangle(x + 68, y + 653, x + 77, y + 641, x + 86, y + 653, gold, TRUE);
        }
        label(x + 102, y + 657, "画面左下で、保持中の勢いの向きと速さを確認できるよ。", gold, FontKinds::HudTitle);
    }
    const int u = x + 1105;
    rect(u - 183, y + 134, 366, 514, 20, deep);
    buttonArt(u, y + 166, pad, right, held, float(frame - lesson.release) / 26);
    const char* key = pad ? (right ? "LT トリガー" : "RT トリガー") : (right ? "右クリック" : "左クリック");
    center(u, y + 481, key, paper, FontKinds::HudNumber);
    center(u, y + 531, "長押し", gold, FontKinds::Default45);
    rect(u - 118, y + 600, 236, 10, 5, teal);
    if (held) rect(u - 118, y + 600, 10 + int(progress * 226), 10, 5, gold);
    if (frame >= lesson.release && frame < lesson.release + 54) center(u, y + 614, "離す！", mint);
    rect(cx - 195, y + 694, 390, 58, 28, gold);
    center(cx, y + 710, pad ? "A ボタンで続ける" : "左クリックで続ける", ink, FontKinds::HudTitle);
}
