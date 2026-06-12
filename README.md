# live-page-augment-wf

[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE)

本番Webページを**無改変でミラー**し、**新セクションを差し込んだワイヤーフレーム**を作って、
**SP/PCのプレビュー画像**を出し、各自の **Figma 公式 MCP** で「編集可能要素」として反映するスキル。
**Claude Code / Codex の両方**で使える。

## はじめかた（かんたん3ステップ）

1. このリポジトリを取得する
   ```bash
   git clone https://github.com/takumi-aib/live-page-augment-wf.git
   ```
   （GitHub の「Code → Download ZIP」でも可）
2. `live-page-augment-wf` フォルダを **Claude Code か Codex で開く**
3. こう打つ:
   ```
   このスキルをセットアップして。SETUP.md の手順どおりに進めて。
   ```

あとはエージェントが自動でセットアップします。**あなたの手作業は2つだけ**:
- **Gemini API キーを1回貼る**（https://aistudio.google.com/app/apikey で取得）
- **Figma の「Allow」を1クリック**（Figma反映を使う場合のみ。ブラウザが開く）

## 使い方（セットアップ後）
エージェントにこう頼むだけ:
```
https://example.com/ の○○の下に、△△のCTAセクションを差し込むWFを作って。SPプレビューを見せて。
```

## 中身
| ファイル/フォルダ | 役割 |
|---|---|
| `SETUP.md` | エージェント用セットアップ手順（これを読ませる） |
| `SKILL.md` | Claude Code 用スキル定義・詳細マニュアル |
| `AGENTS.md` | Codex 用ガイド |
| `install.sh` | 依存インストーラ（venv/Playwright/系ツール確認） |
| `requirements.txt` | Python 依存 |
| `.env.example` | 環境変数テンプレート（キーはコピー先の `.env` にのみ書く） |
| `.mcp.json` | Claude Code 用 Figma MCP 宣言（OAuth・トークン非保持） |
| `codex/` | Codex 用エージェント定義・Figma MCP 雛形 |
| `scripts/` | 本体スクリプト（A〜G） |
| `presets/` | セクションのプリセット（text-cta / video-carousel / custom） |
| `templates/` `references/` | テンプレート・解説 |

## 必要なもの
- Python 3.9+、`wget`（ミラー必須）。video-carousel を使うなら `ffmpeg` も。
- Gemini API キー（コピー案生成・動画サムネ選定）。
- Figma反映を使うなら Figma 公式 MCP（Claude Code 推奨）。

> セキュリティ: この配布物に API キーや個人情報は含まれていません。キーは各自の `.env` にのみ設定してください。
