# Figma反映モード — 選び方と実装比較

3モードを用意。レビュー段階や受け手（デザイナー/ビジネス）に応じて使い分ける。

## Mode A — 画像fill単一フレーム

**使うとき**
- とりあえずSlack で共有したい
- ピクセル一致の確認だけ
- レビュー初期で「方向性OKか」確認したい

**実装**
- `scripts/figma_push_image.py` が指示書を生成
- Claude Code 経由で `mcp__figma__use_figma` でフレーム作成 → `upload_assets` で画像fill

**コスト**: 1フレーム + 1画像アップロード。最速

## Mode B — セクション分割

**使うとき**
- 「このセクションだけ修正したい」
- セクション順を入れ替えたい
- 部分的に高解像度に差し替えたい

**実装**
- `scripts/capture_sections.py` で各セクションを 390px幅でPNG出力
- `scripts/figma_push_sections.py` が VERTICAL auto-layout の root + セクションフレーム配列を生成
- 各フレームに `upload_assets` で個別画像fill

**コスト**: N+1 フレーム + N アップロード。中

## Mode C — フル構造化

**使うとき**
- デザイナーがそのまま編集
- テキスト/色/間隔を Figma だけで調整したい
- 本実装のReactコンポーネント設計の前段モックとして

**実装**
- 各プリセットが `build_figma_structured.py` を提供（プリセット責務）
- `scripts/figma_push_structured.py` が呼んで JS を生成
- Frame / Text / Rectangle / Ellipse すべて Figma ネイティブで配置
- サムネだけ image fill（要 upload_assets）

**コスト**: 高（プリセット側に構造記述が必要）

## モード比較表

| | Mode A | Mode B | Mode C |
|---|--------|--------|--------|
| 構築コスト | ★ | ★★ | ★★★ |
| 後の編集自由度 | ✕ | ◯ | ◎ |
| セクション差し替え | ✕ | ◯ | ◎ |
| テキスト編集 | ✕ | ✕ | ◎ |
| 色変更 | ✕ | ✕ | ◎ |
| デザイナー引き渡し | △ | ◯ | ◎ |
| 速さ | ◎ | ◯ | △ |

## おすすめワークフロー

1. **第一稿**: Mode A で見せて方向性合意
2. **中間稿**: Mode B でセクション単位の差し替え案を比較
3. **最終WF**: Mode C で構造化、デザイナーへハンドオフ
