---
name: live-page-augment-wf
description: |
  稼働中の本番Webページに任意の新セクションを追加するWF（モック）を作る汎用スキル。
  本番HTML/CSSを無改変でミラー化→新セクション差し込み→ローカルプレビュー→Figma反映（画像fill/セクション分割/フル構造化の3モード）まで一括対応。
  セクションの中身はプリセットを切り替えるだけで自由（動画カルーセル/テキストCTA/画像バナー/FAQ/ステップ説明/完全カスタム）。

  トリガー例:
    - 「本番ページに○○セクションを追加するWFを作って」
    - 「料金ページに動画案内セクションを追加するWFを作って」
    - 「LPに新しいFAQセクションを足してFigmaに反映」
    - 「○○のURLの△△セクション下にCTAバナーを差し込みたい」
    - 「申込フォームの下にキャンペーン告知セクションを追加するモックを」
version: 1.0.0
dependencies:
  tools: ["wget", "Playwright"]
  optional_tools: ["yt-dlp", "ffmpeg"]
  packages: ["Pillow", "google-genai", "python-dotenv", "Jinja2"]
  env: ["GEMINI_API_KEY"]
  mcp: ["figma"]
---

# /live-page-augment-wf — 本番ページにセクションを追加するWFスキル

## 1. 概要 / 使用シーン

稼働している本番Webページに「**新セクションを差し込むWF**」を作るときに使うスキル。LPに新しいFAQやCTAを追加したり、料金ページに動画案内を載せたり、申込フォームにキャンペーン告知を足したりするケースに対応します。

**3つの強み**
- **本番HTML/CSS は完全無改変**: ローカルミラーに対して差分追加するだけ。だから「ピクセル一致でモック」「実装にそのまま転用可能」が両立
- **追加セクションの中身は自由**: プリセットを選ぶだけ。動画カルーセル／テキストCTA／FAQ／画像バナー／完全カスタム…用途別に切り替え可能
- **Figma反映が3モード**: 画像fill単一フレーム / セクション分割 / フル構造化 — レビュー段階に応じて選択

## 2. 必要環境 / セットアップ

このスキルは**単独で動く**（aiagent-base リポジトリ外でも可）。初回は **`bash install.sh` 一発**で venv 作成・Python依存・Playwright・系ツール確認まで完了する。
> 配布版を受け取った場合は、まず **`SETUP.md`** をエージェント（Claude Code / Codex）に読ませて「このスキルをセットアップして」と指示すれば自動でセットアップされる。

### 自動で入るもの（install.sh）
- Python 3.9+ の `.venv` と依存（`requirements.txt`: Playwright / Pillow / Jinja2 / python-dotenv / google-genai / yt-dlp）
- Playwright Chromium

### 別途必要な系ツール（install.sh が存在チェックして案内）
- `wget` (`brew install wget`) — 本番ページのミラー取得（必須）
- `ffmpeg` (`brew install ffmpeg`) — video-carousel の自動サムネ用フレーム抽出（任意）

### キー / 連携（SETUP.md のエージェント手順で設定）
- `.env` の `GEMINI_API_KEY`（コピー案生成・動画サムネ選定で使用）
- Figma MCP — Figma反映時のみ（Claude Code は同梱 `.mcp.json` / `claude mcp add`、初回ブラウザで「Allow」1クリック）

> 注: Gemini 初期化はリポジトリ内では `tools/bootcamp_utils.py`、単独配布時は同梱の `scripts/gemini_client.py` に自動フォールバックする。

## 3. ワークフロー（Phase A〜G）

```
[A] ミラー取得 → [B] 挿入位置検出 → [C] プリセット選択
        ↓
[D] コンテンツ生成（プリセット依存・任意）
        ↓
[E] 新セクション挿入 → [F] ローカルプレビュー → [G] Figma反映（3モード）
```

| Phase | 担当 | スクリプト | 概要 |
|-------|------|-----------|------|
| A | コア | `scripts/mirror_page.py` | `wget` で本番URL+全アセットをローカルへ。SPAなら Playwright フォールバック |
| B | コア | `scripts/inspect_html.py` | `<section>` / modules.css クラスを列挙、挿入マーカー候補を提示 |
| C | コア+対話 | (AskUserQuestion) | `presets/*/meta.json` を列挙してユーザーに選択させる |
| D | プリセット | `presets/{name}/build.py` | プリセット固有のコンテンツ生成（動画サムネ自動選定など） |
| E | コア | `scripts/inject_section.py` + `neutralize_hydration.py` | マーカー置換で差分追加。本番CSS/JS は触らない |
| F | コア | `scripts/preview_local.py` + `capture_sections.py` | http.server起動→Playwrightでスマホ/PC全ページ + セクション単位PNG出力 |
| G | コア | `scripts/figma_push_{image,sections,structured}.py` | 3モードでFigmaに反映 |

## 4. プリセット一覧（v1.0）

| プリセット | 用途 | 追加CSS | 追加JS | 動画/画像生成 |
|-----------|------|---------|--------|--------------|
| `video-carousel` | 動画カルーセル+モーダル再生 | あり | あり（カードclick→Vimeo iframe） | yt-dlp + ffmpeg + Gemini Vision |
| `text-cta` | 大見出し+本文+CTAボタン | あり | なし | コピー案生成（任意） |
| `custom` | ユーザー手書きHTML/CSS/JS | ユーザー指定 | ユーザー指定 | なし |

v1.1 以降に追加予定: `image-banner`, `faq`, `steps`

## 5. 主要スクリプトと使い方

### Phase A — ミラー取得
```bash
python scripts/mirror_page.py \
  --url "https://example.com/page" \
  --out output/wireframes/my-case
```

### Phase B — 挿入位置検出
```bash
python scripts/inspect_html.py \
  --html output/wireframes/my-case/mirror/page/index.html \
  --hint "料金プランセクションの直下"
```

### Phase D+E — プリセットビルド & 挿入
```bash
python scripts/inject_section.py \
  --base output/wireframes/my-case/mirror/page/index.html \
  --preset video-carousel \
  --inputs presets/video-carousel/sample_inputs.json \
  --marker '</section><section class="PricingSection_'
```

### Phase F — プレビュー
```bash
python scripts/preview_local.py --root output/wireframes/my-case/mirror
# → preview_mobile.png / preview_pc.png / sections/*.png を生成
```

### Phase G — Figma反映
```bash
# Mode A
python scripts/figma_push_image.py \
  --file-key ZGtYwSpFyFE9g7e04o4SbR \
  --target-node 1:3 \
  --image output/wireframes/my-case/preview_mobile.png

# Mode B
python scripts/figma_push_sections.py \
  --file-key XXX --target-node 1:3 \
  --sections-dir output/wireframes/my-case/sections

# Mode C（プリセット責務）
python scripts/figma_push_structured.py \
  --file-key XXX --target-node 1:3 \
  --preset video-carousel \
  --inputs presets/video-carousel/sample_inputs.json
```

## 6. 出力ディレクトリ構造（実行後の典型例）

```
output/wireframes/{case}/
├── mirror/                          # Phase A: 本番ローカルコピー（無改変）
├── _sections.json                   # Phase B: 検出した挿入位置候補
├── _inputs.json                     # Phase C+D: プリセットへの入力
├── mirror/.../index_with_section.html # Phase E: 改変版HTML
├── mirror/.../section.css           # Phase E: 追加CSS
├── mirror/.../section.js            # Phase E: 追加JS（任意）
├── mirror/.../assets/               # Phase D: 生成サムネ等
├── preview_mobile.png               # Phase F: スマホスクショ
├── preview_pc.png                   # Phase F: PCスクショ
├── sections/                        # Phase F: セクション単位PNG
└── spec.md                          # 任意: 施策設計書（templates/spec_template.md から生成）
```

## 7. Figma反映モード 比較表

| | Mode A 画像fill | Mode B セクション分割 | Mode C フル構造化 |
|---|----------------|-------------------|------------------|
| 1回の Figma 構築コスト | ★☆☆ 低 | ★★☆ 中 | ★★★ 高 |
| 後からセクション差し替え | ✕ | ◯（フレーム単位） | ◎（要素単位） |
| デザイナーが直接編集 | △（image書き替え） | ◯ | ◎ |
| 用途 | 初稿レビュー / SNS共有 | 中間レビュー / 範囲確認 | 最終WF / デザイン引き渡し |
| プリセット依存 | なし | なし | あり（プリセットが build_figma_structured.py を提供） |

## 8. 既知の制限

- **対応フレームワーク**: v1.0 は Next.js (SSR) と通常HTMLのみ。WordPress / Vue / Svelte は v1.1 で対応予定
- **本番ドメイン制限**: Vimeo等が embed domain restriction を持つ場合、ローカル `127.0.0.1:8765` で再生不可（プレビューは静止画のみで確認）
- **CSS 解析**: Mode C で本番デザインを真似する場合、CSS変数・色は手動でプリセットに記述する必要あり
- **動画サイズ**: video-carousel プリセットで `yt-dlp` がDLする映像は最低でも 50MB／動画。ディスク容量に注意
- **Gemini API rate limit**: 連続して呼ぶと「Connection reset by peer」が出ることがある（中央フレームへのフォールバック実装済み）

## 9. 関連スキル

- **[banner-creator](../banner-creator/)** — 画像バナーを自動生成（`image-banner` プリセットで連携）
- **[nanobanana](../nanobanana/)** — 汎用画像生成（プリセット内で任意呼び出し可能）
- **[lp-wireframe-updater](../lp-wireframe-updater/)** — Manus等HTMLの単発編集・既存WFの部分更新
- **[lp-designer](../lp-designer/)** — LP制作ワークフロー全体

## 10. 使用例

典型フロー（video-carousel プリセットで、料金ページに動画アーカイブセクションを追加する場合）:

```bash
# A: 対象ページをミラー（SPA なら --fallback）
.venv/bin/python scripts/mirror_page.py --url "https://example.com/pricing/" --out output/wf/v1
# B: 挿入位置候補を検出（--hint で近いセクションを推薦）
.venv/bin/python scripts/inspect_html.py --html output/wf/v1/mirror/.../index.html --hint "料金プランの直下"
# E: マーカー位置に差し込み
.venv/bin/python scripts/inject_section.py --base <html> --preset video-carousel \
  --inputs presets/video-carousel/sample_inputs.json --marker "</section><section class=\"PricingSection_"
# F: SP/PC プレビュー画像
.venv/bin/python scripts/preview_local.py --root output/wf/v1/mirror --page .../index_with_section.html --out output/wf/v1/preview
# G: figma_push_*.py が出力する JS 指示を figma MCP で実行して反映
```

## 11. プリセットを新しく追加したい場合

→ [`references/preset_authoring_guide.md`](references/preset_authoring_guide.md) を参照。`presets/{name}/` ディレクトリを作って `meta.json` `section.html.tmpl` `section.css` `build.py` の4ファイルを置くだけで完成します。
