# ゲーム制作履歴

[現在の進捗](../HANDOFF.md) · [マップ制作履歴](../../MomentumMapEditor/Docs/HISTORY.md)

以下は制作時点の記録。パスは特記がなければゲーム側ルートを基準にする。

## 2026-12-31 出勤ルートの操作説明

成功後の補足映像は本編との見分けがつきにくいため、コマのセリフに変更。旧映像は ResourceEdit/Commute/Archive に保存。目的説明の時点で下層シーンの更新を止めていたため、セリフの表示を GameScene に移した。実演の表示中だけ下層を停止する。整理後に Release x64 ビルド成功。

## 2026-12-28　住民 Avery Brooks

[制作フォルダ](../ResourceEdit/NPCModel/Avery) の Source に Meshy の FBX と画像、Reference.png に四面図を保存。Blender 5.3.1 で source.py → eyes.py → optimize.py → rig.py → compare.py の順に実行。再生成時は編集済みファイルを退避する。共通骨格は親フォルダの NPC_Common_v1.blend を読み込む。

- Raw.blend は 1,057,188 三角形。AveryHD.blend は眼窩のシェイプキー、左右の立体眼と上まぶた、鼻先の色補正を含め 1,090,308 三角形。AveryLight.blend と AveryIdle.blend は各 97,151 三角形。Comparison.png と BodyComparison.png は左から元、修正後、軽量版。
- AveryIdle.blend は髪込み約 1.90 m、足元原点。共通骨格 22 本と NPC_Idle_v1（30 fps、1～120、121 は閉じキー）。再読込後に画像の内包、最大 4 ウェイトと合計 1、目の Head 割当、全 121 フレームの足元固定と始終一致を確認。待機の正面は Idle.png、斜めは IdleView.png。
- ゲーム用変換時は虹彩の頂点色と鼻のマスクをベイクして確認する。実機表示と負荷は未確認。

## 2026-12-28　制作環境の整理

制作元を ResourceEdit に集約し、旧 PlayerWork は PlayerModel/Work、住民は NPCModel に移した。Project/Data は約970 MBから約440 MBに縮小。旧マップと比較用 HD の読み込み先を変更し、Release x64 ビルドに成功した。確認ログと計測の生データを整理し、HD 比較の集計を残した。

## 2026-12-28　青果店主と船頭

### 共通骨格と店主

ゲーム側 ResourceEdit/NPCModel/Grocer フォルダの青果店主は GrocerRigged.blend が最新（95,432三角形）。Meshyの顔立ちと体を残して目元を立体化し、口ひげ周辺を補正。表情の追加作業は保留。旧試作の頭部に戻さない。

共通骨格は NPC_Common_v1.blend（22本）、待機は NPC_Idle_v1（30fps、1～120、4秒ループ）。Idle.mp4 が確認用。Blenderで体格を変えたリグへの動作流用を確認済み。船頭Marlowでも共通待機を検証済み。実機負荷計測は未実施。四面図はマップ側 ResourceEdit/CanalCity/Residents/ にある。

CanalBend の MarketRelay/NPC_Grocer (135.25,0,348.55)、Y回転264度。MorningFruitShop (136.5,0,349.1) は既存の FruitStand を使用。RelayPart.visualPath は FruitStand/Visual、mesh_0105.x。Unityでは緑のカプセルと向きの線。保存後 Export Market Relay で WorkshopApproach の次に NPC Grocer 135.25 0 348.55 264 を出力。今回は同じ行をゲーム側に直接反映。Unity再出力は未確認。

ResourceEdit/NPCModel/Grocer/ExportGrocer.py と ConvertGrocer.ps1 で Project/Data/Model/Residents/Grocer.mv1 を作成。

GameScene で4秒待機、影、深度を描画。コマ起動後に GreetingCameraEvent で店主と14.6秒の字幕会話。GameScene の UpdateGreeting / DrawGreeting。FまたはYで各イベントを個別にスキップ。最初の「おーい！」で店主が右手を振る。ResourceEdit/NPCModel/Grocer/ExportWave.py → ConvertWave.ps1 → Project/Data/Model/Residents/GrocerWave.mv1。NpcBase の任意の greetingFile を話者のみ3秒再生、前後0.16秒で待機とブレンド。DxLib単体で手首と足の座標を確認。

主人公は ResourceEdit/PlayerModel/Work/GrocerGreeting.py → ConvertGreeting.ps1 → Project/Data/Model/Player/Animation/GrocerGreeting.mv1。Player::GreetingPose で会話時計に同期。左手の挨拶、会釈、胸に手、コマへの振り向き、笑顔。CheckGreeting.cmd で877フレームの足位置と手首の復帰を確認。ゲーム内の画角と見え方は未確認。

店主は高さ約275から190へ縮小。Stageの静的カプセル（高さ190、半径34）、主人公は165、25。DxLib単体読み込みと Release x64 ビルド成功。通常起動で店先の画角、字幕、スキップ復帰、接地、横からの押し戻しを確認する。

住民追加は Project/Src/Object/Npc/NpcBase.h を継承し Residents.h の CreateResident に登録。足元原点、4ウェイト、待機30fps。Unityは MarketRelay 直下に NPC_型名 を置き、同種は複製可。Gizmoの寸法は現在店主用。CollisionManager::CapsuleToCapsule の平行時の最近点補正済み。

### Captain Marlow

ゲーム側 ResourceEdit/NPCModel/Marlow/Export/ に Marlow.mv1（実行用）、Marlow.fbx、MarlowColor.png（体・衣装）、MarlowIris.png（虹彩）を配置済み。DxLib単体でMV1読み込み、待機アニメーション0（長さ121）、22本の骨と2枚のテクスチャの読み込みを確認。ゲーム内の表示・負荷は未確認。Residents.h への登録、UnityのMarketRelayへの配置、コース出力は未実施。

制作元はゲーム側 ResourceEdit/NPCModel/Marlow/Source/ の Meshy_AI_Captain_Marlow_20261228_texture_fbx。四面図はマップ側 ResourceEdit/CanalCity/Residents/03_Boatman.png。旧試作 ResourceEdit/NPCModel/Boatman/ と区別し、今後は Marlow を使用。Raw.blend（966,934三角形）から顔立ち・白ひげ・衣装を残し、眼窩をシェイプキーで調整。白目、虹彩、瞳孔、反射、上まぶたを立体化。MarlowHD.blend（997,494三角形）、MarlowIdle.blend（採用軽量版125,114三角形、身長約1.904m、足元原点）。袖と胸の縞を保つため削減を抑えた。

NPC_Common_v1（最大4ウェイト）に既存の NPC_Idle_v1 を適用。30fps、1〜120の4秒ループ、121は閉じキー。Blenderで全121フレームの足元固定と始終一致を確認。比較は ResourceEdit/NPCModel/Marlow/Comparison.png、待機は Idle.png と IdleView.png。同フォルダの source.py → eyes.py → optimize.py → rig.py で再生成。ゲーム側ルートから Blender 5.3 -b -P ResourceEdit/NPCModel/Marlow/ExportMarlow.py → ResourceEdit/NPCModel/Marlow/ConvertMarlow.ps1 → ResourceEdit/NPCModel/Marlow/CheckMarlow.cmd で出力・検査。

## 2026-12-28　主人公 R15

OP・操作中とも Project/Data/Model/Player/PlayerR15Rig.mv1 を使用。読み込み失敗時は PlayerR15.mv1、次に Player.mv1。瞳の描画はユーザー確認済み。表情、左右の脚に連動する腰装備、ガラスの疑似反射は Player.cpp、GameScene.cpp、DefaultVSBody.hlsli、DefaultPS.hlsl に実装し Release x64 ビルド成功。

その後、首の面が内向きだったため ResourceEdit/PlayerModel/Work/ExportR15.py で書き出し時に反転。ResourceEdit/PlayerModel/Work/ConvertR15.ps1 で変換し、ゲーム用MV1を差し替え済み。修正前は ResourceEdit/PlayerModel/Work/PlayerR15RigBeforeNeck.mv1。首修正後の再ビルドは Project.exe を開けず LNK1104。モデル差し替えは再起動で反映。首の見え方はユーザー確認に委ねている。次回ビルド時は実行中のゲームに注意。

上記の LNK1104 は首修正時の記録。フォルダ整理後のビルドは成功した。

### 造形と検証

現在の制作データは ResourceEdit/PlayerModel/OpeningBody/R15/。まず Details.png と Motion.png を確認。編集は Pose15.blend（Tポーズ・ポーズモード）、動作確認は Mechanic15.blend（Idle）。接写は Glove.png、Grip.png、Palm.png、Hip.png、Wallet.png、Quarter.png、Wake.png。正面と背面は Idle.png、FullBack.png。

ユーザーが「首から上はこれで行く」と明示したのは R12。ResourceEdit/PlayerModel/OpeningHead/R12/Mechanic12.blend が頭部の基準。R15にも引き継ぎ済み。元主人公の正面の印象、琥珀色の目、自然な口元、全方向のシルエットと表情の自由度を重視。髪、帽子、ゴーグル、リボンを含め維持する。R15の全身は最新の制作版で、採用確定は頭部まで。

R13でHD版の体、骨格とモーションに頭部を接続。R14で上着、立ち襟、袖、インナー、胸の革ベルト・金具、腕を新造。R15で指なし手袋、腕輪、腰ベルト、工具ポーチ、青い筒と吊り輪、リュックを新造。コレクション15～20に分割。紺、生成り、蜂蜜色の布、濃い革、真鍮、青緑の意匠をそろえた。

56ボーン（指は左右計30本）、16アクション、Performanceに表情18項目。腰装備は左右のUpLegのローカル回転に応じて持ち上げるドライバー付き。脚を上げる際の吊り輪やポーチの干渉に注意。KomaWakeの171フレーム付近はコマを左手に載せ右人差し指を使う接写。指とコマの接触はゲーム側でも要確認。

ResourceEdit/PlayerModel/Work/VerifyBody15.py で両ファイルを再読込。16動作の各3時点で骨と頭部の変換を検査。参照画像の欠落、新規装備のウェイト合計異常、検査したオブジェクトの無効ドライバーなし。全フレームの貫通検査は未実施。Blender評価時は全身676,441三角形、新規装備163,592三角形。

組み込み前の検証時点では旧モデルを使用。以下の HD 計測値は R15 の結果ではない。

### 再開時の注意（保留）

次の候補はハーフパンツ、太ももの装備、後ろの垂れベルト、膝まわり、靴下、ブーツ。まだ提案段階。R15では旧パンツの一部を切り詰めて腰当てを重ねたため、脚を上げた時の境界や古い金具跡を重点確認。完成度重視で前後左右・接写・Idle・Run・JumpLoop・KomaWakeで見比べる。処理負荷にも配慮する。

作業ルートは D:\Project\MOMENTUM_RELAY。Blender 5.3 はユーザー側で開いておく必要なし。PowerShellから & 'D:/Program Files/Blender Foundation/Blender 5.3/blender.exe' -b -t 8 -P ResourceEdit/PlayerModel/Work/VerifyBody15.py で再検査可能。ResourceEdit/PlayerModel/Work/BuildBody15.py は R14/Pose14.blend を入力にR15を上書き生成する。次版ではR15/Pose15.blendから開始し、出力先・スクリプト名をR16等に分け、既存版を残す。

## 2026-12-27　旧モデルと HD の比較

当時の通常版は128,332三角形。HD は比較ビルドだけで使用した。現在は OP・通常操作とも R15。

導入は対岸で主人公が左手に乗せた小型ロボ「コマ」のフライホイールを右人差し指で回し、目が点灯して工房へ誘う。専用カメラ演出から操作チュートリアルに接続。通常時は肩の横を浮遊追従。接写用に指先の形状、握り、手袋と肌の境界、手の甲の色ムラを調整してきた。

HD版はMeshyの分割版とテクスチャ付き素材から作業した1,922,819三角形。以前の約100万の細分化テストとは別。既存リグ・モーション移植と髪や服飾の揺れが作業テーマ。接写でも服の厚みや重なりが自然に見えることを重視。

- ResourceEdit/PlayerModel/HD/PlayerHD.blend、.fbx、.mv1、Animation/、Texture/
- 確認用は同フォルダの Opening.mp4、RunDetail.mp4、Jacket.png、Detail.png。作業資料は ResourceEdit/PlayerModel/Work/HDSource、hdRig.py、hdExport.py、hdValidate.py 等。

### 1080p の平均 FPS

内部1920×1080、Debug窓1440×810。i5-11400F、GTX 1660 SUPER。計測用に両ビルドで窓表示、垂直同期・FPS制限なし。OP約13.4秒、待機340フレーム、同じ往復移動＋ジャンプ1080フレーム。平均FPSは各列とも12.8万→192万。

| 場面 | Release | Debug |
| --- | ---: | ---: |
| OP 全体 | 253.4 → 106.8 | 116.5 → 106.2 |
| OP 中の手元 | 286.7 → 109.8 | 118.0 → 112.9 |
| 待機 | 241.7 → 111.7 | 65.3 → 62.2 |
| 移動＋ジャンプ | 240.7 → 103.2 | 63.6 → 61.3 |

移動中16.67ms超過率はRelease 0→0.09%、Debug 9.35→21.39%。HD版OPでもRelease 2.44%、Debug 2.88%超過。平均60超でも常時60保証はできない。[集計表](../ResourceEdit/PlayerModel/Work/HDPerf/summary.csv)、計測の生CSVは整理済み（base＝旧通常版、high＝HD）。

当時の案は接写だけ HD に切り替える方式。未採用。再検討時は読み込み停止、手とコマの接触、髪と服の貫通、スキップ復帰に注意する。

## 2026-12-26　工房と大水車

工房に到着したら、風車→制御装置→シャッター→作業台でF/Yを2回押して「大水車の異音」受注。運河側の点検足場と荷物リフトを実装。17_WheelService/MovingDeck の上昇中に限り奪取時の上向き成分を17に補正、自分に使用時の上限42.5。他の対象は従来の32。工房側から通常前進しながらの着地と、可動床の昇降追従を検証。点検から依頼完了まで実装済み。

作業台で受注後、上流大水車の回転に合わせて異音・火花。足場で左クリック/RTで停止、F/Yで異物を除去、左クリック/RTで戻すと完了。自分への使用で自動再開しても完了にはならず、再奪取・還元可能。状態はCityMap::WheelJob、足場判定は17_WheelService/InspectionDeck/Landing/BoxSurface、効果音はData/Sound/Wheel*.wav。セッション内のみ。[異音発生時](../../MomentumMapEditor/ResourceEdit/CanalCity/Previews/Workshop/WheelFault.png) と [完了時](../../MomentumMapEditor/ResourceEdit/CanalCity/Previews/Workshop/WheelComplete.png) の画像を参照。

## 展示版の導入と HUD

CanalBend 導入変更：MarketRelay.txt 末尾の WorkshopApproach から対岸 (130.5,0.55,348) に開始。GameScene の UpdateApproach / DrawApproach で移動・視点→橋の荷箱でジャンプ→ダッシュ。工房の風車・制御装置、リフトの勢い操作は DrawLesson で図解。Release x64 ビルド済み。

ゲージの実装箇所は Project/Src/Scene/Game/GameScene.h と .cpp の UpdateApproach / DrawBasics。移動 moveGoalMs=1000、視点 lookGoalMs=600。入力中のみ個別に累積し、中断しても維持。両方達成後25更新で次へ。荷箱への接近だけではスキップしない。工房到着・勢い保持・シャッター開放による案内終了は残している。

Release x64 ビルド成功。次に通常起動でゲージの見え方、途中停止・再開、キーマウと実機パッドの切替、荷箱前でジャンプ案内が間に合うかを確認。工房までの自動試走と Approach*.png はゲージ追加前。

1/2の操作説明とF10タイムアタックの受付・表示を停止。MarketRelay.txtは風車にも必要なので維持。クエスト・手帳はGameScene.cpp、勢いはMomentumIndicator.cpp、共通描画はCommon/WorkshopHud.h。速度表示は保持ベクトルの大きさ×0.4 m/s、ゲージ1目盛り0.6 m/s。作業台・手帳・異物の案内は描画時に Input::GetIns().LastInputKinds() を参照し、false は F、true は Y のみ表示。

## 旧タイムアタック（展示版では停止中）

旧仕様（展示版では停止中） CanalBendでF10は市場→港の試走開始・再挑戦、F11は通常プレイ復帰。移動開始から集中中も実時間で計測。順番に通過し、落水時は直前の地点に復帰。案内、速度、自己付与回数、ベストを表示。

移動・奪取の高速対応と市場→港のタイムアタックを実装。配置をUnityへ移管し、住宅の柵を避ける進路、港の再加速用風車、船着き場と最後のジャンプ案内を調整。Release x64 ビルド済み。

実ゲームで移動・視点・ジャンプ・右クリックを自動入力。ワープや速度の直接変更なし。24フレーム間隔の自己付与入力で2回完走（8.20秒／9.86秒、自己付与各11回、最高69.1km/h、計測中のフレーム平均58.5km/h）。一時テストコードは撤去済み。手動プレイの評価は未完了。

### 当時の未確認項目

1. F10で手動試走。倉庫後の右折で約20km/hまで減速。28フレーム間隔では港の植え込みで停止する場合があり、手前のジャンプで通過可能。高速時に早跳びすると手すり外でもゴールになり得る。速度差に強い進路とゴール判定を検討。
2. フレーム数が同じでも実時間に差がある。描画負荷と移動のフレーム依存を切り分ける。集中時の対象切替・解除、可動足場の停止／再開、旧モードも手動確認。
