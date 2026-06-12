"""共通ユーティリティ（環境変数・Gemini client・パス操作）。

このモジュールはコア／プリセット双方から `from common import ...` で使われる。
"""
from __future__ import annotations

import json
import os
import re
import sys
from pathlib import Path

# aiagent-base リポジトリの tools/ を import path に追加
THIS = Path(__file__).resolve()
SKILL_ROOT = THIS.parent.parent
REPO_ROOT_GUESS = SKILL_ROOT.parent.parent.parent  # .claude/skills/.../ -> repo root
TOOLS_DIR = REPO_ROOT_GUESS / "tools"
if TOOLS_DIR.exists() and str(TOOLS_DIR) not in sys.path:
    sys.path.insert(0, str(TOOLS_DIR))


def get_gemini_client():
    """Gemini client を返す。

    - リポジトリ内では aiagent-base/tools/bootcamp_utils.py の get_client() を優先。
    - 単独 zip 配布時（tools/ が import path に無い）は、同じ scripts/ 内の
      ベンダリング版 gemini_client.get_client() にフォールバックする。
    どちらも APIキー（GEMINI_API_KEY / GOOGLE_API_KEY）未設定なら None。
    """
    try:
        from bootcamp_utils import get_client  # type: ignore
        return get_client()
    except Exception:
        pass
    try:
        from gemini_client import get_client  # vendored fallback (standalone)
        return get_client()
    except Exception as e:
        print(f"[common] Gemini client unavailable: {e}", file=sys.stderr)
        return None


def gemini_model(default: str = "gemini-2.5-pro") -> str:
    return os.environ.get("GEMINI_PRO_MODEL", default)


def ensure_dir(path: Path) -> Path:
    path.mkdir(parents=True, exist_ok=True)
    return path


def write_json(path: Path, data: dict, indent: int = 2):
    ensure_dir(path.parent)
    path.write_text(json.dumps(data, ensure_ascii=False, indent=indent), encoding="utf-8")


def read_json(path: Path) -> dict:
    return json.loads(path.read_text(encoding="utf-8"))


def slugify(text: str, max_len: int = 40) -> str:
    s = re.sub(r"[^a-zA-Z0-9_\-]+", "-", text).strip("-").lower()
    return (s[:max_len] or "section")


def list_presets() -> list[dict]:
    """presets/*/meta.json を読み込んで一覧返す。"""
    presets_dir = SKILL_ROOT / "presets"
    results = []
    for p in sorted(presets_dir.iterdir()):
        if not p.is_dir():
            continue
        meta_file = p / "meta.json"
        if not meta_file.exists():
            continue
        try:
            meta = read_json(meta_file)
        except Exception as e:
            print(f"[common] failed to read {meta_file}: {e}", file=sys.stderr)
            continue
        meta["_dir"] = str(p)
        results.append(meta)
    return results


def load_preset_build(preset_name: str):
    """presets/{name}/build.py の build() 関数を import して返す。"""
    preset_dir = SKILL_ROOT / "presets" / preset_name
    build_file = preset_dir / "build.py"
    if not build_file.exists():
        raise FileNotFoundError(f"Preset build script not found: {build_file}")
    import importlib.util
    spec = importlib.util.spec_from_file_location(f"preset_{preset_name}", build_file)
    mod = importlib.util.module_from_spec(spec)
    # presets/{name} ディレクトリを sys.path に
    sys.path.insert(0, str(preset_dir))
    spec.loader.exec_module(mod)
    return mod


if __name__ == "__main__":
    print(f"SKILL_ROOT = {SKILL_ROOT}")
    print(f"TOOLS_DIR  = {TOOLS_DIR} (exists={TOOLS_DIR.exists()})")
    print(f"presets    = {[p['name'] for p in list_presets()]}")
