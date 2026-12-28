# MOMENTUM RELAY 制作データ

通常起動はゲーム側ルートの Play-R15.cmd。Project/Data は通常プレイとモデル読み込み失敗時の予備データに使用する。制作・変換コマンドの作業ディレクトリは MOMENTUM_RELAY。

| 場所 | 内容 |
|---|---|
| PlayerModel/OpeningBody/R15 | 現行の Pose15.blend と Mechanic15.blend |
| PlayerModel/Animation、Texture | 共通モーションとテクスチャ |
| PlayerModel/Work | 旧 PlayerWork。変換・検査スクリプト、convert、計測結果 |
| PlayerModel/Archive、Previews | 旧モデルのバックアップと確認動画 |
| NPCModel | 共通骨格 NPC_Common_v1.blend、青果店主 Grocer、船頭 Marlow、旧試作 Boatman |
| KomaModel | 相棒のモデル、Animation、Texture |
| StageModel | 旧ステージの制作素材とモデル |
| Map | 旧マップ、確認画像、振り子のパッチ |
| OptionalData/Maps | --harbour、--tutorial、旧市街の計測用。これらのモードでは Project と ResourceEdit の位置関係を維持 |
| Tables | フォント、サウンド、パラメーター編集用 Excel。マクロ実行時は出力先を確認 |

## ゲームへの反映

- 主人公は R15 の作業ファイルで PlayerModel/Work/ExportR15.py を実行し、同じ Work の ConvertR15.ps1 で変換する。中間ファイルは OpeningBody/R15/Export。ゲームには PlayerR15Rig.mv1 と Texture の PNG を反映する。
- 青果店主は NPCModel/Grocer/GrocerRigged.blend と同じフォルダの ExportGrocer.py、ConvertGrocer.ps1 を使用。挨拶は ExportWave.py、ConvertWave.ps1。ゲーム側のフォルダ名は Model/Residents のまま。
- 船頭は NPCModel/Marlow の ExportMarlow.py、ConvertMarlow.ps1、CheckMarlow.cmd を使用。未登録のため Export に保管。採用時に Marlow.mv1、MarlowColor.png、MarlowIris.png を Project/Data/Model/Residents にコピーし、Residents.h への登録と Unity の配置・出力を行う。
- マップの正本は隣の MomentumMapEditor/Assets/Maps/CanalBend.unity。街の再出力には専用の判定変換と Drives 再生成が必要。[Unity 側の出力手順](../../MomentumMapEditor/README.md) を参照。
- PlayerModel/CompareHD.html 用の比較画像と FullHD 全フレームは Work/Comparison にある。旧 Opening 連番は比較用の3枚のみ保存。openingClip.py で動画を再作成する場合は全343枚の再撮影が必要。
