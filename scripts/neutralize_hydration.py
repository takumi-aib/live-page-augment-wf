"""Next.js / React のクライアントサイドhydrationを無効化する。

WF表示の際、Next.jsバンドルが起動すると静的SSR HTMLが書き換えられて、
追加したセクションが消えてしまう。本ファイルは hydration用JSの src を
data-orig-src にリネームすることでブラウザに読み込ませない。

本実装転用時はこのステップは不要（Reactコンポーネント化するため）。
"""
from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path


NEXT_CHUNKS_RE = re.compile(
    r'(<script[^>]*?)src="([^"]*?/_next/static/chunks/[^"]+)"',
    re.IGNORECASE,
)


def neutralize_nextjs(html: str) -> str:
    """Next.js の `_next/static/chunks/*.js` の src を data-orig-src にrename。"""
    return NEXT_CHUNKS_RE.sub(
        lambda m: m.group(1) + 'data-orig-src="' + m.group(2) + '" data-disabled-for-wf="true"',
        html,
    )


def main():
    parser = argparse.ArgumentParser(description="HTMLからNext.js hydration scriptを無効化")
    parser.add_argument("--html", required=True, help="対象HTMLファイル（in-place 書き換え）")
    args = parser.parse_args()
    p = Path(args.html).resolve()
    before = p.read_text(encoding="utf-8")
    after = neutralize_nextjs(before)
    p.write_text(after, encoding="utf-8")
    count_before = len(NEXT_CHUNKS_RE.findall(before))
    count_after = len(NEXT_CHUNKS_RE.findall(after))
    print(f"[neutralize] {p}: disabled {count_before - count_after} script tags", file=sys.stderr)


if __name__ == "__main__":
    main()
