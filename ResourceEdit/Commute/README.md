# 出勤チュートリアルの実演映像

Release x64 をビルド後、ゲーム本体のルートで次を実行する。通常のウィンドウは表示せず、ゲームの描画結果だけを収録する。既存の連番は上書きする。

```powershell
New-Item -ItemType Directory -Force ResourceEdit/LessonFrames | Out-Null
Start-Process -FilePath "$pwd/Project/x64/Release/Project.exe" -WorkingDirectory "$pwd/Project" -ArgumentList '--record-lessons' -WindowStyle Hidden -Wait
& ./ResourceEdit/Commute/Pack.ps1
```

GameScene::StageLesson がマップ上の各駆動部を基準にカメラと主人公を配置し、Player::TransferMomentum で実演する。無音・896×504。60fps。最初の2本は各450枚、最後の1本は300枚。Take、Give、Boost の順。補足はコマのセリフで表示する。旧補足映像は Archive に保管。通常の追従カメラを使い、長押し時は集中と方向調整の表示も収録する。撮影後に events.txt の transfer と着地位置を確認する。実演は等速で再生し、CommuteLessonScene でボタンのイラストが映像と連動する。各動作のフレームを変えた場合は再生側と Pack.ps1 の検査も更新する。収録データは Project/Data/Lessons に出力。連番と events.txt は確認後に整理してよい。
