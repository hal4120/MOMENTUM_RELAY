# ゲーム本体の引き継ぎ

2026-12-31 更新 · [起動方法](README.md) · [Unity 側の状況](../MomentumMapEditor/HANDOFF.md) · [検証記録](Docs/HISTORY.md)

## 次のチャットはゲーム部分から再開

ユーザーの希望で街づくりはここで一旦停止。現状の街並みを維持し、景観の追加制作や下記の街区の仕上げは再依頼まで保留。

現在の展示版は導入と操作練習から最初の依頼「大水車の異音」の完了まで。進行はセッション内のみ。下の「現在遊べる範囲」を起点にする。出勤ルートの仮組みをゲームに反映済み。実装はゲーム側 4574293、Unity 側 67b783b までが対応する。

## 次回は出勤チュートリアルの通し確認から

[Play-R15.cmd](Play-R15.cmd) で起動。Release x64 はコード整理後にビルド成功。最後のセリフ修正後の実機確認は未実施。

- 荷台を止めて渡る → 台車で赤いレバーを押して跳ね橋を下ろす → 荷揚げ機の上向きの勢いで緑の踊り場へ飛ぶ。工房到着後は下記の「現在遊べる範囲」に沿って仕事①まで確認する。
- GameScene::CheckCommuteLesson が目的を先に伝える。コマのセリフ中は移動・視点変更・能力操作ができ、先に成功した操作の説明が後から出ないことを確認。橋を渡ったら、奪う前に「あの高い踊り場まで飛びたいね。荷揚げ機から上向きの勢いをもらおう！」が一度だけ出る。自己付与の説明は奪った後。
- 実演だけ CommuteLessonScene をロード画面なしで PushScene し、ゲームを一時停止する。左クリックで閉じ、画面端のガイドで練習。成功後の単押し・直接還元の補足はコマが話す。長押しやジャンプ中にポップアップが割り込まないかも確認する。
- [実演映像の再収録手順](ResourceEdit/Commute/README.md)。3本ともプレイヤー視点、無音、60fps。奪う・渡す映像は集中中の見回しと緑の点灯、渡す説明は左下の保持表示も確認。実機での滑らかさは未確認。

## 運河の水泳

クロールは鎖骨と胸の回転を連動させ、肘から腕を戻す動きに修正済み。GameScene の UpdateWaterEffects で着水、水面ジャンプ、各泳法の手首と足元に合わせて波紋と飛沫を生成する。波紋は WaterPS の b6 で最大16個、飛沫は DrawSpray で最大256粒。水面描画を切ると波紋は非表示。実機では高所からの着水とクロールの入水タイミングを確認する。

CanalBend の River メッシュから水域と水面を取得。無入力で立ち泳ぎ、移動で犬かき、移動＋左Shift／パッドXでクロール、Space／Aで水面ジャンプ。カメラが水面下に入ったときだけ SceneFinishPS の青みと屈折が有効。水泳の原本は ResourceEdit/PlayerModel/Work/Swim.py と同 Animation の TreadWater、DogPaddle、FrontCrawl。Release x64 ビルド済み。実機では岸への復帰と水面を跨ぐ視点を確認する。

## CanalBend 全域の街並み

橋詰の雰囲気を両岸に広げ、MarketRelay/CanalDistricts の17地区に住宅91点を含む565点と石畳17メッシュを追加。原本はゲーム側 ResourceEdit/CanalCity/Source/CanalDistricts。Unity 再読込と再出力の一致を確認。実機での通行、遠景と負荷は未確認。

街づくりを再開する場合のメモ。NPCの追加や新しい行動の制作はいったん保留。既存の3人とその動作は維持し、街並みの変更に伴う経路・接地の修正は行う。

- [街区全体の俯瞰図](../MomentumMapEditor/ResourceEdit/CanalCity/Concepts/BridgeMarketAerial.png) と [プレイヤー目線の商店街](../MomentumMapEditor/ResourceEdit/CanalCity/Concepts/BridgeMarketStreet.png) が目標。ユーザーはこの風景を細部まで再現したい。似た建物での代用は避ける。
- 橋と船着き場に人と荷物が集まり、広場に店が並び、その裏に暮らしの場が広がったと感じられる配置を目指す。玄関がどの道に面するか、住人がどこを通るかを考え、住宅をまばらに置いただけに見える箇所を解消する。
- 再開時の提案は、橋からアーチを見たときの左右の店並みと、その奥の屋根・路地・中庭を両図と照合すること。まず建物の向き、間隔、高低差、階段へのつながりを整え、次に日よけ、洗濯物、植栽、店先の道具を詰める。橋の荷箱と通路、冒頭の画角、操作開始時の視線を保つ。

MarketRelay/WallPatrol は城壁の街側を回る巡回路。BridgeMarketRampartStairs は庭の間の48段と踊り場、通りを跨ぐアーチ。歩行面は2枚の傾斜判定。BridgeMarketRampartWalk は見張り塔4基を回る石床と手すり、灯具。BridgeMarketWatchFlags は屋上旗と日輪旗。初回生成用は Unity 側 ResourceEdit/CanalCity/Source/BridgeMarketDinghy/WallSetup.cs.txt。巡回路の街側に4つの出入口を開け、MarketRelay/TowerRoofs の BridgeMarketLookout1～4 に接続。各塔は外階段40段と屋上へ下りる6段、旗竿の方位盤、三脚望遠鏡（装飾）、ベンチ、手すり。初回生成は作業コピーで WallSetup.cs と Lookouts.cs を同じ Editor に置き、WallPatrol がある状態で WallSetup.Roofs を実行。ゲームで上り下り、カメラ、眺望を確認。

MarketRelay/RampartQuarter は遊歩道のさらに上、城壁沿いの住宅街。住宅8棟と城壁のつる、BridgeMarketRidgeWalk（鉄柵と花）、BridgeMarketTowerCourt（石畳と静水の水盤）、BridgeMarketTowerTerrace（見張り塔のそばの住宅を75cm上げ、5段の石段で接続）を追加。地形の変更も可。石造部の初回生成用は Unity 側 ResourceEdit/CanalCity/Source/BridgeMarketDinghy/RidgeSetup.cs.txt。mesh_0034・0059～0061・0068・0070～0076 を共用。階段から城壁までの景観とテラスの上り下りは実機確認待ち。

MarketRelay/Promenade は上段の運河沿い約72m。3か所の階段を開け、石柱と鉄柵、花とつる、舗装、中央の踊り場を BridgeMarketPromenade にまとめた。住宅5棟、ベンチ6脚、街灯6本、糸杉の花壇4基、物干し3組。共用モデルは mesh_0034・0059・0068・0071～0076。初回生成用の PromenadeSetup.cs.txt は Unity 側 ResourceEdit/CanalCity/Source/BridgeMarketDinghy。上からの眺めと下段からの花の見え方は実機確認待ち。

MarketRelay/UpperCourt はパン屋裏から上がる階段の先。住宅6棟と石畳、オレンジの木2本、石の植栽枠、ベンチ2脚、糸杉の花壇4基、街灯4本、物干し3組。石畳と植栽枠は BridgeMarketUpperCourt で一体。初回生成用の UpperCourtSetup.cs.txt は Unity 側 ResourceEdit/CanalCity/Source/BridgeMarketDinghy。街全体の再出力時は共用モデル mesh_0034・0059・0061・0068・0071～0076 の対応を確認。階段から広場への見通しと各玄関への道は実機確認待ち。

MarketRelay/WellCourt に青果店裏の連棟住宅、花屋から井戸に続く路地の住宅2棟、物干し2組、糸杉の花壇2基を追加。既存の mesh_0071・0072・0074・0075・0076 を共用。街全体の再出力時は番号とモデルの対応も確認する。MarketRelay/BakerCourt にアーチから階段・パン屋裏の中庭へ続く石畳、バルコニー住宅、オレンジの木とベンチ各2、街灯3、糸杉の花壇2、物干しを追加。mesh_0034・0059・0061・0071・0073・0075 を共用。石畳の初回生成用 BakerLaneSetup.cs.txt は Unity 側 ResourceEdit/CanalCity/Source/BridgeMarketDinghy に保管。Unity 再出力、単体検査、Release x64 ビルド済み。ゲーム内の見た目と操作感はユーザー確認待ち。両リポジトリに未コミットの変更と新規ファイルが多数あるため、作業開始時に両方の差分を確認し、既存成果を保護する。

当面、街区の新規モデルは Codex で制作し、テクスチャ・配置・判定まで進める。Meshy 用四面図を渡して受け取り待ちにする工程は休止。

## 現在遊べる範囲

**展示版は最初の依頼「大水車の異音」の完了まで。** 進行はセッション内のみ。

1. 対岸でコマを起動し、背後の青果店主と字幕で会話する。各イベントは F / Y で個別にスキップできる。
2. 移動と視点を練習し、荷箱を越える。横移動する荷台を左長押しで狙って離し、止めた荷台を渡る。中央の台車に同じ操作で渡す。両方向で跳ね橋が下りる。
3. 対岸の右にある荷揚げ機の上昇中に勢いを奪い、前進しながら右長押しを離す。緑の踊り場に着地すると帰路の門と工房が開く。坂を下り、作業台で F / Y を2回押して受注する。
4. リフトで点検足場へ移動し、左クリック / RT で水車を停止。F / Y で異物を除去し、左クリック / RT で勢いを戻す。自己付与による自動再開では完了しない。

## 実装と確認状況

| 項目 | 現在の状態 |
| --- | --- |
| 主人公 | OP・通常操作とも PlayerR15Rig.mv1。失敗時は PlayerR15、次に Player。瞳は確認済み、首の面は修正済み。追加制作は保留 |
| 青果店主 | Grocer の待機、手振り、主人公の挨拶、14.6 秒の会話を実装。操作開始後16秒で荷車に出発し、7秒立ち止まって積み荷を確認。帰店後24秒待機。GrocerRigged.blend から ExportTrip.py と ConvertTrip.ps1 で歩行と確認動作を再出力 |
| 船頭 Marlow | NPC_MarlowMarket がカフェから魚市場を往復。初回12秒、帰着後22秒着席。接客は17秒の滞在中に実行。MarlowIdle.blend と ExportTrip.py、ConvertTrip.ps1 で歩行・離着席・接客を再出力。MarlowSeated は ExportSeated.py と ConvertSeated.ps1 で再出力。旧 Marlow は立ち姿用に維持 |
| Avery Brooks | [制作データ](ResourceEdit/NPCModel/Avery)。花屋から共同井戸に往復。AveryWalk.mv1 は ExportWalk.py と ConvertWalk.ps1 から再出力。NPC 行に続く Walk 行はその住民の経路。旧配置は待機を維持。プレイヤーが前にいると停止 |
| 展示用 HUD | 1 / 2 の旧ガイドと F10 タイムアタックは停止中。仮組みでは TutorialRoute.txt と TutorialMarket.txt を併用。前者がない場合は MarketRelay.txt に戻る |

整理後に Release x64 ビルド成功。マップのモデル・判定・テクスチャ参照は確認済み。整理後のゲーム起動と Blender 再出力は未確認。

## 未確認項目（街並みの確認は保留）

- [ ] 通常起動で首の見え方、店先の画角、字幕、手振り、スキップ復帰、接地、横からの押し戻しを確認。
- [ ] 移動・視点ゲージの中断と再開、キーボードとパッドの切替、荷箱前のジャンプ案内を確認。
- [ ] 開始地点のアーチ通路・石窯パン屋・青果店兼住宅・花屋のバルコニーと日除け・花鉢・木陰の石ベンチ・パン屋前のオレンジの荷車・岸辺の魚市場・荷揚げクレーン・魚の陳列台・漁船・橋の両側の手こぎ舟・船3艘の上下動と乗船時の足元・水際の石段・橋から広場の石畳・橋の旗付き石柱・球飾りの石柱・岸辺の係船柱と係留ロープ・木樽・水辺のカフェ席と注文窓、青果店裏の共同井戸、Marlow の離着席・接客と Avery の向き、橋への動線と負荷を確認。

街の朝の機械演出、2件目の仕事、暴走機械を鎮める最終仕事は構想段階。[物語の草案](STORY.md) ではナレーションを使わず、会話で親方の出張と二人の関係を伝える。


## 大水車の修理後
.75秒後とその1秒後に WheelClank.wav を小さく鳴らし、字幕で港の方角を示す。操作は継続。破片は従来の青い金属片のまま。Release x64 ビルド済み。音量、間隔、字幕の実機確認待ち。
