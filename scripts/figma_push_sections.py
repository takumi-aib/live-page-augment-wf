"""Figma反映 Mode B: VERTICAL auto-layout の root + 各セクションを子フレーム（image fill）。

入力: sections/ ディレクトリ（_sections.json + 各セクションPNG）
出力: Claude Code (Figma MCP) で実行する指示書MD or 直接JSコード
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path


def build_js(file_key: str, target_node: str, sections: list, root_x: int, root_y: int,
             frame_prefix: str = "sp-sections") -> str:
    """use_figma 用 JavaScript を生成。
    各セクションフレームを作成し、IDを返す。画像fillは別途 upload_assets で実施。
    """
    sec_lines = []
    for s in sections:
        # ファイル名 = name + .png（拡張子除去想定）
        name = s["name"]
        height = s["height"]
        sec_lines.append(f'  {{ name: "{name}", height: {height} }},')
    return f"""
const wfPage = figma.getNodeById('{target_node}');
await wfPage.loadAsync();
await figma.setCurrentPageAsync(wfPage);

const root = figma.createFrame();
root.name = '{frame_prefix}';
root.layoutMode = 'VERTICAL';
root.primaryAxisSizingMode = 'AUTO';
root.counterAxisSizingMode = 'FIXED';
root.resize(390, 100);
root.itemSpacing = 0;
root.fills = [{{ type: 'SOLID', color: {{ r:1, g:1, b:1 }} }}];
root.x = {root_x};
root.y = {root_y};
wfPage.appendChild(root);

const sections = [
{chr(10).join(sec_lines)}
];

const frameMap = {{}};
for (const s of sections) {{
  const f = figma.createFrame();
  f.name = s.name;
  f.layoutMode = 'NONE';
  f.resize(390, s.height);
  f.fills = [];
  f.clipsContent = true;
  f.layoutAlign = 'STRETCH';
  root.appendChild(f);
  frameMap[s.name] = f.id;
}}
return {{ rootId: root.id, frameMap }};
"""


def main():
    parser = argparse.ArgumentParser(description="Figma Mode B: セクション分割の指示書")
    parser.add_argument("--file-key", required=True)
    parser.add_argument("--target-node", required=True)
    parser.add_argument("--sections-dir", required=True,
                        help="sections/_sections.json と各PNGがあるディレクトリ")
    parser.add_argument("--root-x", type=int, default=0)
    parser.add_argument("--root-y", type=int, default=0)
    parser.add_argument("--frame-prefix", default="sp-sections")
    parser.add_argument("--out", default=None)
    args = parser.parse_args()

    sec_dir = Path(args.sections_dir).resolve()
    sec_json = sec_dir / "_sections.json"
    if not sec_json.exists():
        print(f"_sections.json not found in {sec_dir}", file=sys.stderr)
        sys.exit(1)
    sections = json.loads(sec_json.read_text(encoding="utf-8"))

    js = build_js(args.file_key, args.target_node, sections, args.root_x, args.root_y, args.frame_prefix)

    md_lines = [
        "# Figma反映 Mode B — セクション分割",
        "",
        f"- fileKey: `{args.file_key}`",
        f"- targetNode: `{args.target_node}`",
        f"- セクション数: {len(sections)}",
        "",
        "## Step 1: `mcp__figma__use_figma` でフレーム階層を作成",
        "",
        "```javascript",
        js.strip(),
        "```",
        "",
        "## Step 2: 各セクションフレームに `mcp__figma__upload_assets` で画像をアップロード",
        "",
        "各セクションごとに: `nodeId=<frameMap[name]>`, `count=1`, `scaleMode=FILL` で URL取得 →",
        "`curl -F file=@<sections_dir>/<name>.png` で POST → 返ってきた `imageHash` を",
        "`mcp__figma__use_figma` で fill として適用。",
        "",
        "セクションファイル一覧:",
    ]
    for s in sections:
        md_lines.append(f"  - {s['name']}.png  (h={s['height']})")

    text = "\n".join(md_lines)
    if args.out:
        Path(args.out).write_text(text, encoding="utf-8")
        print(f"[figma-sections] wrote {args.out}", file=sys.stderr)
    else:
        print(text)


if __name__ == "__main__":
    main()
