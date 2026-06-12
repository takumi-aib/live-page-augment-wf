"""Phase E: ベースHTML + プリセット出力 を差分マージし、新HTMLを書き出す。

ベースHTML は完全無改変。CSS/JS は追加ファイルとして書き出し、HTML には link/script タグを差し込む。
プリセットの build.py を呼び、コンテンツ生成→HTMLマージまでを行う。
"""
from __future__ import annotations

import argparse
import re
import shutil
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from common import load_preset_build, read_json, ensure_dir  # type: ignore
from neutralize_hydration import neutralize_nextjs  # type: ignore


def inject_css_link(html: str, css_href: str) -> str:
    """最後の <link rel="stylesheet" ...> または </head> 直前に追加。"""
    # Strategy: 最後の <link rel="stylesheet"> の直後に挿入。
    matches = list(re.finditer(r'<link[^>]*rel="stylesheet"[^>]*/?>', html))
    insertion = f'<link rel="stylesheet" href="{css_href}"/>'
    if matches:
        last = matches[-1]
        end = last.end()
        return html[:end] + insertion + html[end:]
    # フォールバック: </head> 直前
    return html.replace("</head>", insertion + "</head>", 1)


def inject_js_script(html: str, js_src: str, defer: bool = True) -> str:
    """`</body>` 直前に <script src="..."> を追加。"""
    attr = ' defer' if defer else ''
    tag = f'<script src="{js_src}"{attr}></script>'
    if "</body>" in html:
        return html.replace("</body>", tag + "</body>", 1)
    return html + tag


def inject_section_html(html: str, marker: str, new_section_html: str) -> str:
    """マーカー文字列の直後に new_section_html を挿入。"""
    if marker not in html:
        raise ValueError(f"marker not found in base HTML:\n  {marker[:120]}")
    return html.replace(marker, marker + new_section_html, 1)


def main():
    parser = argparse.ArgumentParser(description="ベースHTMLに新セクションを差し込む")
    parser.add_argument("--base", required=True, help="ベースHTMLのパス（書き換えない・コピー先で操作）")
    parser.add_argument("--preset", required=True, help="プリセット名（presets/{name}/）")
    parser.add_argument("--inputs", required=True, help="プリセットへの入力JSONファイル")
    parser.add_argument("--marker", required=True,
                        help="HTML中の挿入マーカー文字列。例: '</a></div><div class=\"...\">'")
    parser.add_argument("--out-html", default=None,
                        help="出力HTMLパス（省略時は base と同階層に index_with_section.html）")
    parser.add_argument("--css-out", default=None,
                        help="追加CSSファイル名（省略時は section.css）")
    parser.add_argument("--js-out", default=None,
                        help="追加JSファイル名（省略時は section.js）")
    parser.add_argument("--neutralize-nextjs", action="store_true",
                        help="Next.js の hydration JS を無効化（WF表示用）")
    args = parser.parse_args()

    base_path = Path(args.base).resolve()
    base_dir = base_path.parent
    out_html = Path(args.out_html).resolve() if args.out_html else base_dir / "index_with_section.html"
    css_name = args.css_out or "section.css"
    js_name = args.js_out or "section.js"

    # Copy base HTML to out_html
    shutil.copy(base_path, out_html)
    html = out_html.read_text(encoding="utf-8")

    # Load preset build module and call build()
    preset_mod = load_preset_build(args.preset)
    inputs = read_json(Path(args.inputs).resolve())

    print(f"[inject] preset={args.preset}, inputs={inputs.keys()}", file=sys.stderr)
    result = preset_mod.build(inputs=inputs, output_dir=base_dir)
    # build() must return: {html, css, js (optional), assets (list of paths copied)}

    # Write CSS / JS files alongside the HTML
    css_text = result.get("css", "")
    if css_text:
        (base_dir / css_name).write_text(css_text, encoding="utf-8")
        html = inject_css_link(html, f"./{css_name}")

    js_text = result.get("js", "")
    if js_text:
        (base_dir / js_name).write_text(js_text, encoding="utf-8")
        html = inject_js_script(html, f"./{js_name}", defer=True)

    # Insert section HTML at marker
    html = inject_section_html(html, args.marker, result["html"])

    # Neutralize Next.js hydration if requested
    if args.neutralize_nextjs:
        html = neutralize_nextjs(html)

    out_html.write_text(html, encoding="utf-8")
    print(f"[inject] OK -> {out_html} ({len(html):,} bytes)")
    print(f"[inject]   + CSS: {base_dir / css_name if css_text else '-'}")
    print(f"[inject]   + JS : {base_dir / js_name if js_text else '-'}")


if __name__ == "__main__":
    main()
