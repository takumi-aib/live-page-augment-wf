# AGENTS.md — Codex 用スキルガイド（live-page-augment-wf）

Codex（および AGENTS.md を読む任意のエージェント）向けに、このスキルの使い方をまとめる。
Claude Code は `SKILL.md` を入口に使うが、内容（A〜G フロー・スクリプト）は共通。

## このスキルは何か
稼働中の本番Webページを**無改変でミラー**し、**新セクションを差し込んだワイヤーフレーム（モック）**を作り、
**SP/PC のプレビュー画像**を出す。さらに各自の **Figma 公式 MCP** で「編集可能要素」として反映できる。

## セットアップ
初回は `SETUP.md` の手順を上から実行（`bash install.sh` → `.env` に `GEMINI_API_KEY` → 必要なら Figma MCP）。
以降、Python は **`.venv/bin/python`** を使う。

## いつ使うか（トリガー）
- 「本番ページに○○セクションを追加するWFを作って」
- 「申込フォームの下にキャンペーン告知セクションを追加するモックを」
- 「LPに新しいFAQ/CTAを足してFigmaに反映」

## ワークフロー（Phase A〜G）と呼び出し方
すべてスキルフォルダ直下で `.venv/bin/python scripts/<script>.py` として実行する。

| Phase | コマンド例 | 役割 |
|-------|-----------|------|
| A ミラー | `scripts/mirror_page.py --url "<URL>" --out output/<name>` | 本番+全アセットをローカルへ（SPAは `--use-playwright`） |
| B 挿入位置 | `scripts/inspect_html.py --html <mirror>/index.html --out <name>/_sections.json` | `<section>`/CSSクラスを列挙、挿入マーカー候補 |
| C プリセット選択 | `scripts/common.py`（`list_presets()`） | `presets/*/meta.json` を一覧。`text-cta`/`video-carousel`/`custom` |
| D コンテンツ生成 | プリセットの `build.py`（inject から自動呼び出し） | 動画サムネ自動選定など（任意） |
| E 挿入 | `scripts/inject_section.py --base <html> --marker "<marker>" --preset <name> --inputs <inputs.json>` | 本番CSS/JS無改変で差分追加 |
| F プレビュー | `scripts/preview_local.py` / `scripts/capture_sections.py` | SP/PC全ページ + セクション単位PNG |
| G Figma反映 | `scripts/figma_push_{image,sections,structured}.py` | **JS指示(Markdown)を出力する**。それを figma MCP で実行 |

各スクリプトの詳細な引数は `SKILL.md`「5. 主要スクリプトと使い方」を参照。

## Figma反映の重要な注意
`figma_push_*.py` は **実際の Figma 操作はせず、実行すべき JavaScript 指示を Markdown で出力するだけ**。
出力された JS を、登録済みの **figma MCP ツール**（Claude Code: `mcp__figma__use_figma` 等）で実行して反映する。
Codex で figma MCP が使えない場合は、WF生成＋プレビューまでを Codex で行い、Figma反映だけ Claude Code で実施してよい（成果物は共通）。

## 機密の扱い
- API キーは `.env` のみ。出力やコミット、共有物に含めない。
- ミラー結果・生成PNG は `output/` に出る。配布対象ではない。
