#!/usr/bin/env bash
# live-page-augment-wf インストーラ（非対話）
# venv 作成 → Python依存 → Playwright Chromium → 系ツール確認 → 疎通。
# APIキー投入と Figma MCP 登録はここでは行わない（SETUP.md のエージェント手順で扱う）。
set -u

SKILL_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "$SKILL_DIR"

echo "==> live-page-augment-wf セットアップ開始 ($SKILL_DIR)"

# 1) Python 確認
PY="${PYTHON:-python3}"
if ! command -v "$PY" >/dev/null 2>&1; then
  echo "✗ python3 が見つかりません。Python 3.9+ を入れてください。" >&2
  exit 1
fi
echo "==> Python: $($PY --version 2>&1)"

# 2) venv
if [ ! -d ".venv" ]; then
  echo "==> .venv を作成"
  "$PY" -m venv .venv || { echo "✗ venv 作成に失敗" >&2; exit 1; }
fi
VENV_PY=".venv/bin/python"

# 3) Python 依存
echo "==> pip install -r requirements.txt"
"$VENV_PY" -m pip install --upgrade pip >/dev/null 2>&1
"$VENV_PY" -m pip install -r requirements.txt || { echo "✗ pip install に失敗" >&2; exit 1; }

# 4) Playwright Chromium
echo "==> playwright install chromium"
"$VENV_PY" -m playwright install chromium || echo "⚠ playwright chromium のインストールに失敗（ネットワーク等を確認）"

# 5) 系ツール確認（pip 不可。無ければ案内のみ）
echo "==> 系ツール確認"
MISSING=""
for t in wget ffmpeg yt-dlp; do
  if command -v "$t" >/dev/null 2>&1; then
    echo "  ✓ $t"
  else
    echo "  ✗ $t が無い"
    MISSING="$MISSING $t"
  fi
done
if [ -n "$MISSING" ]; then
  echo "  → 次でインストールできます（macOS）: brew install$MISSING"
  echo "    （wget=ミラー必須 / ffmpeg・yt-dlp=video-carousel の自動サムネ用）"
fi

# 6) .env 準備（実キーは書かない）
if [ ! -f ".env" ]; then
  cp .env.example .env
  echo "==> .env を作成（GEMINI_API_KEY は未設定。SETUP.md の手順で投入）"
fi

# 7) 疎通テスト
echo "==> 疎通テスト（プリセット列挙）"
if "$VENV_PY" scripts/common.py; then
  echo "==> ✓ セットアップ完了。次は SETUP.md の『APIキー投入』『Figma MCP 登録』へ。"
else
  echo "✗ 疎通テストに失敗" >&2
  exit 1
fi
