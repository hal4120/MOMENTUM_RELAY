# ポストエフェクトの追加

SceneBase はワールドの仕上げ後、UI の描画前に、登録順に演出を重ねる。
入力は直前に成功した描画結果。描画に失敗した場合は一時画面を切り替えず、同じ入力を次の演出に渡す。
SSAO、ブルームなど、専用の深度や中間画面が必要な処理は GameScene 側で扱う。

## 既存の実装を選ぶ

- 画面だけを使う場合は GrayScalePostEffect を参考に PostEffectBase を継承する。
- 強度や時間を渡す場合は FocusLinesPostEffect を参考に ParameterPostEffect<T> を継承する。
- 追加画像を重ねる場合は MenacingPostEffect のように基底コンストラクターの第2引数にファイル名を渡す。
- 時間で終了する演出は DamageFlashPostEffect、外部から終了する演出は GoalDirectionPostEffect を参照する。

## シェーダーと C++ の対応

| スロット | 用途 |
| --- | --- |
| t0 | 直前の画面 |
| t1 | 任意の追加画像。読み込みと解放は基底クラスが行う |
| b0 | ピクセルシェーダーに渡すパラメーター |

構造体は HLSL と同じ順序で定義し、16 バイト単位に揃える。配列や float3 の配置にも注意する。
コンストラクターで parameters の初期値を設定する。初期化時にリセットが必要なら OnInit を使う。
Update で値を変更すると、次の Apply で自動転送される。既存の集中線は更新ごとに 1/60 秒を加算し、ダメージの寿命は TimeScale を反映したフレーム数で管理している。

## 登録と寿命

1. Src/Shader/PostEffect に HLSL を追加し、Project.vcxproj と filters に登録する。Debug と Release の Pixel 指定を確認する。
2. Manager/Shader の ShaderTypeDefine.h と ShaderResourceManager.h に種類と拡張子を除いた名前を登録する。
3. 専用クラスを追加してプロジェクトに登録する。シーンへの追加と解除は次の形で行う。

```cpp
scene->AddPostEffect(new FocusLinesPostEffect(1.5f, 18.0f, 100.0f));
scene->RemovePostEffect<FocusLinesPostEffect>();
```

追加時に所有権がシーンへ移る。呼び出し側では delete しない。手動解除は最初に一致した1件を取り除く。
IsFinished が true の演出はそのフレームの描画後に取り除く。シーン終了時は残った演出も解放される。
新規追加時は単独表示、複数の重ね掛け、終了と再追加、UI の色、シーン切り替えを確認する。
