"""Figma反映 Mode C: フル構造化（プリセット責務）。

各プリセットが `build_figma_structured.py` を提供している場合、その build_figma_structured(inputs)
を呼び出して use_figma 用 JavaScript を取得して返す。

提供されていないプリセットの場合は「未対応」エラーを返す。
"""
from __future__ import annotations

import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from common import read_json, SKILL_ROOT  # type: ignore


def main():
    parser = argparse.ArgumentParser(description="Figma Mode C: フル構造化")
    parser.add_argument("--file-key", required=True)
    parser.add_argument("--target-node", required=True)
    parser.add_argument("--preset", required=True)
    parser.add_argument("--inputs", required=True)
    parser.add_argument("--x", type=int, default=0)
    parser.add_argument("--y", type=int, default=0)
    parser.add_argument("--out", default=None)
    args = parser.parse_args()

    preset_dir = SKILL_ROOT / "presets" / args.preset
    structured = preset_dir / "build_figma_structured.py"
    if not structured.exists():
        print(f"Preset '{args.preset}' does not support Mode C (no build_figma_structured.py).", file=sys.stderr)
        print("Hint: ask the user to write one, or use Mode B (figma_push_sections.py).", file=sys.stderr)
        sys.exit(2)

    import importlib.util
    spec = importlib.util.spec_from_file_location(f"struct_{args.preset}", structured)
    mod = importlib.util.module_from_spec(spec)
    sys.path.insert(0, str(preset_dir))
    spec.loader.exec_module(mod)

    inputs = read_json(Path(args.inputs).resolve())
    js = mod.build_figma_structured(inputs=inputs, x=args.x, y=args.y)

    md = (
        "# Figma反映 Mode C — フル構造化\n\n"
        f"- fileKey: `{args.file_key}`\n"
        f"- targetNode: `{args.target_node}`\n"
        f"- preset: `{args.preset}`\n\n"
        "## Step 1: `mcp__figma__use_figma` で構造を作成\n\n"
        "```javascript\n"
        f"// targetPage = {args.target_node}\n"
        f"const wfPage = figma.getNodeById('{args.target_node}');\n"
        f"await wfPage.loadAsync();\n"
        f"await figma.setCurrentPageAsync(wfPage);\n\n"
        f"{js}\n"
        "```\n\n"
        "## Step 2: 必要に応じて画像（サムネ等）を `mcp__figma__upload_assets` でアップロード→fill適用\n"
        "（プリセットの inputs.thumbnails[] や inputs.images[] にパスがあるはず）\n"
    )

    if args.out:
        Path(args.out).write_text(md, encoding="utf-8")
        print(f"[figma-structured] wrote {args.out}", file=sys.stderr)
    else:
        print(md)


if __name__ == "__main__":
    main()
