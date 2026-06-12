"""Figma反映 Mode A: 単一画像fillフレームとして反映。

実行は Claude Code (Figma MCP) 経由を想定。本スクリプトは
1. 「Figma MCP に投げるべきコマンドの指示書」をMarkdownで出力する
2. もしくは `--dry-print` で実際に Figma に投げる use_figma / upload_assets コードを print する

実行時には Claude Code がこの出力を読み取って Figma MCP ツールを呼ぶ。
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path


INSTRUCTION_MD = """# Figma反映 Mode A — 画像fill単一フレーム

## ファイル情報
- fileKey: `{file_key}`
- targetPage (nodeId): `{target_node}`
- 画像ファイル: `{image_path}`
- フレーム名: `{frame_name}`
- 配置: x={x}, y={y}, width={width}, height={height}

## Claude Code (Figma MCP) 実行手順

1. **新フレーム作成**: `mcp__figma__use_figma`
```javascript
const page = figma.getNodeById('{target_node}');
await page.loadAsync();
await figma.setCurrentPageAsync(page);
const frame = figma.createFrame();
frame.name = '{frame_name}';
frame.resize({width}, {height});
frame.x = {x};
frame.y = {y};
frame.fills = [];
page.appendChild(frame);
return {{ frameId: frame.id }};
```

2. **画像アップロード**: `mcp__figma__upload_assets`（nodeId=新frameのid、scaleMode=FILL）

3. **POST**: 取得した submitUrl に `curl -F file=@{image_path}` で画像送信 → imageHash 取得

4. **fill 適用**: `mcp__figma__use_figma`
```javascript
const frame = await figma.getNodeByIdAsync('<step1で取得したid>');
frame.fills = [{{ type: 'IMAGE', imageHash: '<imageHash>', scaleMode: 'FILL', scalingFactor: 1, opacity: 1 }}];
```
"""


def main():
    parser = argparse.ArgumentParser(description="Figma Mode A: 画像fill単一フレーム指示書出力")
    parser.add_argument("--file-key", required=True)
    parser.add_argument("--target-node", required=True, help="挿入対象ページ/フレームの nodeId（例: 1:3）")
    parser.add_argument("--image", required=True)
    parser.add_argument("--frame-name", default="wf-preview")
    parser.add_argument("--x", type=int, default=0)
    parser.add_argument("--y", type=int, default=0)
    parser.add_argument("--width", type=int, default=None)
    parser.add_argument("--height", type=int, default=None)
    parser.add_argument("--out", default=None, help="指示書MD出力先（省略時は標準出力）")
    args = parser.parse_args()

    image_path = Path(args.image).resolve()
    if not image_path.exists():
        print(f"image not found: {image_path}", file=sys.stderr)
        sys.exit(1)

    # 画像のサイズを取得（指定されてない場合）
    if args.width is None or args.height is None:
        try:
            from PIL import Image
            with Image.open(image_path) as im:
                args.width = args.width or im.size[0]
                args.height = args.height or im.size[1]
        except Exception as e:
            print(f"Failed to read image dimensions: {e}", file=sys.stderr)

    md = INSTRUCTION_MD.format(
        file_key=args.file_key,
        target_node=args.target_node,
        image_path=str(image_path),
        frame_name=args.frame_name,
        x=args.x, y=args.y,
        width=args.width or 1280,
        height=args.height or 800,
    )
    if args.out:
        Path(args.out).write_text(md, encoding="utf-8")
        print(f"[figma-image] wrote {args.out}", file=sys.stderr)
    else:
        print(md)


if __name__ == "__main__":
    main()
