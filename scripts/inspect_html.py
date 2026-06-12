"""Phase B: ミラーHTMLから挿入位置候補（セクション境界）を抽出する。

`<section class="...">` を列挙し、ハッシュ付きCSSモジュールクラス名を抽出。
ユーザーには「○○の下に挿入したい」とヒントを与えて、最終的に挿入マーカー文字列を選択させる。
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path


SECTION_RE = re.compile(r'<section\b([^>]*)>', re.IGNORECASE)
HEADING_RE = re.compile(r'<h[123]\b[^>]*>([^<]+)</h[123]>', re.IGNORECASE)
CLASS_RE = re.compile(r'class="([^"]*)"', re.IGNORECASE)


def inspect(html_path: Path) -> dict:
    text = html_path.read_text(encoding="utf-8", errors="ignore")
    sections = []
    for m in SECTION_RE.finditer(text):
        attrs = m.group(1)
        cm = CLASS_RE.search(attrs)
        classes = cm.group(1) if cm else ""
        # First heading after this section open tag (within 2000 chars)
        snippet = text[m.start(): m.start() + 4000]
        h = HEADING_RE.search(snippet)
        sections.append({
            "offset": m.start(),
            "classes": classes,
            "first_heading": h.group(1).strip() if h else None,
            "main_class": classes.split()[0] if classes else None,
        })

    return {"html": str(html_path), "section_count": len(sections), "sections": sections}


def main():
    parser = argparse.ArgumentParser(description="HTMLから挿入位置候補を抽出")
    parser.add_argument("--html", required=True, help="検出対象のHTMLパス")
    parser.add_argument("--out", default=None, help="JSON出力先（省略時は標準出力）")
    parser.add_argument("--hint", default=None,
                        help="ユーザーヒント（例: '料金プランセクションの直下'）。最も近いセクションを推薦表示")
    args = parser.parse_args()

    result = inspect(Path(args.html).resolve())

    if args.hint:
        hint = args.hint.lower()
        for s in result["sections"]:
            h = (s["first_heading"] or "").lower()
            c = (s["classes"] or "").lower()
            s["_hint_score"] = sum(1 for kw in hint.split() if kw in h or kw in c)
        result["sections"].sort(key=lambda s: -s.get("_hint_score", 0))

    json_text = json.dumps(result, ensure_ascii=False, indent=2)
    if args.out:
        Path(args.out).write_text(json_text, encoding="utf-8")
        print(f"[inspect] wrote {args.out}", file=sys.stderr)
    else:
        print(json_text)

    # Human-readable summary
    print(f"\n--- Sections in {args.html} ({result['section_count']} total) ---", file=sys.stderr)
    for i, s in enumerate(result["sections"][:10]):
        cls = (s["main_class"] or "?")[:50]
        head = (s["first_heading"] or "")[:40]
        print(f"  [{i}] @{s['offset']:>6}  {cls:50s}  | {head}", file=sys.stderr)


if __name__ == "__main__":
    main()
