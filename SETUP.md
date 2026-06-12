# SETUP.md — エージェント用セットアップ手順（Claude Code / Codex 共通）

> このファイルは **AI エージェント（Claude Code または Codex）が読んで自動実行する**ためのランブックです。
> 受け取った人は、この `live-page-augment-wf` フォルダを Claude Code か Codex で開き、こう打つだけ:
>
> ```
> このスキルをセットアップして。SETUP.md の手順どおりに進めて。
> ```
>
> 人の手作業は **(1) Gemini APIキーを1回貼る** と **(2) Figma の「Allow」を1クリック** の2つだけ。
> 残りはエージェントが下記を順に実行します。

---

## エージェントへの指示（上から順に実行）

### 手順0: 前提チェック
- OS を確認（macOS 前提。Linux でも概ね可）。
- `python3 --version` が 3.9 以上か確認。無ければユーザーに導入を促す。

### 手順1: スキルを正しい場所に配置
ユーザーの利用環境に応じて配置する。**すでに適切な場所にあればスキップ**。

- **Claude Code で使う場合**:
  - 全プロジェクトで使う → `~/.claude/skills/live-page-augment-wf/` にこのフォルダを置く
  - 特定プロジェクトだけ → そのリポジトリの `.claude/skills/live-page-augment-wf/` に置く
- **Codex で使う場合**:
  - 任意の場所に置いてよい。加えて `codex/live-page-augment-wf.toml` を、使うプロジェクトの `.codex/agents/` にコピーする（Codex のカスタムエージェントとして登録）。

### 手順2: 依存をインストール
スキルフォルダ直下で:
```bash
bash install.sh
```
これで `.venv` 作成・Python依存・Playwright Chromium・系ツール確認・疎通テストまで自動。
- `wget` が無いと言われたら `brew install wget` を実行（ミラーに必須）。
- video-carousel を使う予定なら `ffmpeg` も `brew install ffmpeg`。

### 手順3: Gemini APIキーを設定 ★人の手作業(1)
- ユーザーに次を尋ねる: 「Gemini API キーを貼ってください（https://aistudio.google.com/app/apikey で取得）」
- もらったキーを `.env` の `GEMINI_API_KEY=` に書き込む（`.env` が無ければ `.env.example` をコピーして作る）。
- **重要**: キーは `.env` にだけ書く。`.env.example` やその他のファイル・コミット・zip には絶対に書かない。
- 確認: `.venv/bin/python -c "from dotenv import load_dotenv,os; load_dotenv(); print('key set:', bool(__import__('os').environ.get('GEMINI_API_KEY')))"`

### 手順4: Figma MCP を登録 ★人の手作業(2)（Figma反映を使う場合のみ）
Figma に「編集可能要素」として反映する機能は、各自の **Figma 公式 MCP** を使う。

- **Claude Code の場合**（どちらか）:
  - A. 同梱の `.mcp.json` を、使うプロジェクトのルートに置く（Claude Code が figma MCP を自動検出）。
  - B. もしくはコマンドで登録:
    ```bash
    claude mcp add --transport sse figma https://mcp.figma.com/mcp
    ```
  - 登録後、Claude Code で `/mcp` → `figma` → `Authenticate` を実行すると**ブラウザが開く**。
  - → **ユーザーは Figma にログインして「Allow」を1クリック**するだけ。トークンは自動保存（ファイルには残らない）。
  - ※ URL や transport（sse / http）が通らない場合は、最新の Figma 公式ドキュメント
    （「Figma MCP server」/「Claude Code and Figma」）で現行の値を確認して調整する。
    Figma Desktop の Dev Mode ローカル MCP（例: `http://127.0.0.1:3845/mcp`）を使う構成も可。

- **Codex の場合**:
  - `codex/figma.mcp.toml` の `[mcp_servers.figma]` ブロックを `~/.codex/config.toml` に追記する。
  - **Codex の MCP 対応は環境により異なるため、まず公式の現行仕様を確認すること**。
    MCP が使えない場合は、このスキルの **WF生成＋プレビュー画像まで** を Codex で使い、
    **Figma反映だけは Claude Code 側で行う**運用を案内する（スクリプト・成果物は共通）。

### 手順5: スモークテスト（動作確認）
text-cta プリセットで、ミラー→挿入→プレビューを通す（外部の公開ページで可）:
```bash
.venv/bin/python scripts/mirror_page.py --url "https://example.com/" --out output/_smoke/v1
# inspect → inject → preview は SKILL.md の「5. 主要スクリプトと使い方」に従って実行
```
SP/PC のプレビュー PNG が出れば成功。完了をユーザーに報告する。

### 手順6: 完了報告
- 入っているもの（venv・Playwright・系ツールの有無・Geminiキー設定有無・Figma MCP 登録有無）を一覧で報告。
- 使い方の入口を案内: 「`本番ページに○○セクションを追加するWFを作って` のように指示してください」。

---

## トラブルシュート
| 症状 | 対処 |
|------|------|
| `wget not found` | `brew install wget` |
| プレビューが真っ白（SPA） | `mirror_page.py --use-playwright` でフォールバック、または `inject_section.py --neutralize-nextjs` |
| 動画サムネが出ない | `ffmpeg` / `yt-dlp` の導入と `.env` の `GEMINI_API_KEY` を確認 |
| Figma MCP が繋がらない | 公式ドキュメントで現行の URL/transport を確認。`/mcp` で再認証 |
| `Gemini client unavailable` | `.env` の `GEMINI_API_KEY` 未設定。手順3を実施 |
