# MOMENTUM RELAY

卒業制作の 3D アクションゲーム。運河の街で整備士の少年と相棒のコマが、機械から「勢い」を取り出し、自分や別の機械に渡して仕事を解決する。

[現在の進捗](HANDOFF.md) · [作業ルール](AGENTS.md) · [制作履歴](Docs/HISTORY.md) · [物語の草案](STORY.md)

## 起動とビルド

1. Visual Studio 2022 に C++、v143、Windows SDK を用意する。DxLib 3.24b の .lib は Project/Lib/DxLib に別途配置する。
2. [Project.sln](Project/Project.sln) を Release x64 でビルドする。HLSL の .cso もビルドで生成する。
3. [Play-R15.cmd](Play-R15.cmd) を実行する。直接起動する場合は Project を作業ディレクトリにして `x64\Release\Project.exe` を実行する。

通常は CanalBend が開く。`--harbour` は旧市街と旧港、`--tutorial` は TutorialStage01 を使用する。旧モードには ResourceEdit/OptionalData/Maps が必要。[Try-HD-Opening.cmd](Try-HD-Opening.cmd) は旧 HD 比較用。

## 基本操作

| 入力 | 動作 |
| --- | --- |
| WASD / マウス | 移動 / 視点 |
| Space / 左 Shift | ジャンプ / ダッシュ |
| 左クリック | 勢いを奪って保持し、保持中なら別の対象に渡す |
| 左長押し → 離す | 集中して対象を選び、実行する |
| 右クリック | 自分に付与する。未保持なら対象から即座に奪って使う |
| F / パッドの Y | イベントのスキップ、作業台や点検場所での操作 |

通常は視線・進路・遮蔽を考慮し、速度に応じ約6.7～16m先まで選択。集中時は約20m、遮蔽物まで。高速時は慣性を保って旋回。自己付与は現在速度に加算し、水平上限は約69km/h。

奪取元と連動部は保持中に停止し、手放すと再開。回転体は接線速度を利用。風車、荷車、電車、振り子、噴水、空中レール、クレーン、リフト等がある。

## 開発資料

- [モデル制作と変換](ResourceEdit/README.md) · [Unity でのマップ編集と出力](../MomentumMapEditor/README.md)
- [GameScene.cpp](Project/Src/Scene/Game/GameScene.cpp) の UpdateGreeting が会話、UpdateApproach・DrawBasics・DrawLesson が導入、UpdateWheelJob と CityMap::WheelJob が依頼を担当する。
- 描画は日光と影、深度、SSAO、水専用シェーダーを使用。演出追加は Src/Object/Common/Effect/EffectBase、画面効果は Src/Scene/Common/PostEffect/PostEffectBase を参照。
