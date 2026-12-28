# 3Dシェーダーエフェクトの追加

最小の例は HitSparkActor と HitSparkShader。画面全体にかける処理は Scene/Common/PostEffect を使う。

## 1. GPU に渡す値を決める

Object/Common/Shader に専用の構造体と EffectShader<T> の派生クラスを置く。
たとえば次の構造体を使う場合、HLSL 側でも同じ順序の float 4個を register(b4) に置く。

```cpp
struct SparkParameters {
    float elapsed, duration, intensity, seed;
};
static_assert(sizeof(SparkParameters) == 16);
```

- 構造体のサイズは16バイト単位。配列や float3 の境界は HLSL 側の配置と照合する。
- 派生クラスのコンストラクターで VS と PS の種類を渡す。通常は PS のみ、頂点変形にも同じ値を使うときは RushAuraShader と同じ Stage::VertexAndPixel を指定する。
- SetParameters で parameters に値を入れる。バッファの生成、転送、解除、破棄は EffectShaderBase が担当する。共有の VS と PS は個別に削除しない。

## 2. 再生と描画を実装する

1. EffectBase を継承し、コンストラクターで寿命を秒単位で渡す。0 は無期限。時間はゲームの TimeScale に従う。
2. DefaultCreateShader で専用シェーダーを生成し CreateShader に渡す。所有者は ActorBase。派生側で保存したポインターは借用なので delete しない。
3. 発生時は位置や色を設定して Restart を呼ぶ。途中からの再開は Play、即時停止は Stop を使う。
4. Draw で描画可否を確認し、パラメーターを設定してから ActorBase::Draw() を呼ぶ。SubDraw に入る時点で定数は転送済み。
5. SubDraw で頂点とインデックスを組み立て、DrawEffectMesh を呼ぶ。最後の個数は三角形数で、インデックス数の3分の1。画像を使う場合は最後にハンドルを追加する。
6. 複数パスで値を変えた場合は StampDustActor のように次の描画前に Apply() で再転送する。

```cpp
DrawEffectMesh(Blend::Additive, vertices, 4, indices, 2);
```

Blend::Alpha は煙などの半透明、Blend::Additive は発光用。どちらも乗算済みアルファを使う。
共通描画は全16スロットを解除してから任意の画像を t0 に設定する。事前に設定したテクスチャは残らない。
深度判定は有効、深度書き込みは描画中のみ無効。終了時はシーン標準の書き込み有効に戻す。

## 3. 登録と確認

- Src/Shader に VS と PS を置き、Project.vcxproj と filters に登録する。Debug と Release の ShaderType を確認する。
- Manager/Shader の ShaderTypeDefine.h と ShaderResourceManager.h に種類と拡張子を除いたファイル名を登録する。
- 初回再生、停止後の再利用、複数同時表示、集中モードでの時間変化、壁の裏、シーン切り替えを確認する。勢いの矢印との同時表示も確認する。
