# CanalDistricts の制作原本

通常の再編集とゲーム用出力は Unity の CanalBend.unity と既存の MarketRelay 出力手順を使用する。この一式は初回生成用。既存の配置を上書きしないよう、追加前のシーンを含む作業コピー限定で使用する。

1. このディレクトリの *.cs.txt を .cs にして Assets/Editor に置く。WallSetup は同名の旧版と併用しない。TSV 2点を Unity プロジェクト直下に置く。
2. コピー内の RelayCourseEditor の出力先を作業用 MarketRelay.txt に変更し、モデル検査は直下の Models と既存ゲームの Models の両方を参照する。
3. Unity バッチで WallSetup.Begin を実行。Models、QuayShops 以下の生成物、CanalBend、MarketRelay.txt を確認する。Districts.Check で再読込と出力を行い audit.tsv の指摘を確認する。

places.tsv は地区・種類・ワールド XYZ・Y回転・寸法係数・モデル番号（0 は新作）。paths.tsv は地区・岸と段・開始 Z・高さ・両端 X・幅。石畳は地区ごとに結合し、既存の地形判定を使う。
