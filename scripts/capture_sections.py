"""モバイル幅でセクション単位のスクショを取る（Figma反映 Mode B 用）。

DOM上の<section>要素を検出し、それぞれの境界ボックス内をclipしてPNG出力する。
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from preview_local import serve_dir  # type: ignore


def main():
    parser = argparse.ArgumentParser(description="セクション境界測定＋セクション単位PNG出力")
    parser.add_argument("--root", required=True, help="HTTP server のルート")
    parser.add_argument("--page", required=True, help="ルート相対のページパス")
    parser.add_argument("--out", required=True, help="出力先ディレクトリ（sections/ が作られる）")
    parser.add_argument("--width", type=int, default=390)
    parser.add_argument("--port", type=int, default=8765)
    parser.add_argument("--archive-id", default=None,
                        help="新セクションのHTML id（追加セクションも個別撮影したいとき）")
    args = parser.parse_args()

    from playwright.sync_api import sync_playwright  # type: ignore

    root = Path(args.root).resolve()
    out = Path(args.out).resolve() / "sections"
    out.mkdir(parents=True, exist_ok=True)
    proc = serve_dir(root, port=args.port)
    try:
        with sync_playwright() as p:
            browser = p.chromium.launch(headless=True)
            ctx = browser.new_context(viewport={"width": args.width, "height": 844}, device_scale_factor=1)
            page = ctx.new_page()
            page.add_init_script(
                """document.addEventListener('DOMContentLoaded', () => {
                  const s = document.createElement('style');
                  s.textContent = 'html,body{overflow-x:hidden !important;}';
                  document.head.appendChild(s);
                });"""
            )
            page.goto(f"http://127.0.0.1:{args.port}/{args.page}", wait_until="domcontentloaded", timeout=20000)
            page.wait_for_timeout(2500)
            full_h = page.evaluate("Math.ceil(document.documentElement.scrollHeight)")
            page.set_viewport_size({"width": args.width, "height": full_h})
            page.wait_for_timeout(500)

            # Discover top-level <section> + optional injected section id
            js = """
            (archive_id) => {
              const out = [];
              const seen = new Set();
              const push = (el, name) => {
                if (!el || seen.has(el)) return;
                seen.add(el);
                const r = el.getBoundingClientRect();
                out.push({name, top: Math.floor(r.top + window.scrollY), height: Math.ceil(r.height)});
              };
              const header = document.querySelector('header'); if (header) push(header, 'header');
              const sections = document.querySelectorAll('section');
              sections.forEach((s, i) => {
                const cls = (s.className || '').split(' ').find(c => c.length) || '';
                const name = cls.split('_')[0] || `section${i}`;
                push(s, `${i}-${name}`);
              });
              const footer = document.querySelector('footer'); if (footer) push(footer, 'footer');
              if (archive_id) {
                const a = document.getElementById(archive_id);
                if (a) push(a, archive_id);
              }
              return out;
            }
            """
            info = page.evaluate(js, args.archive_id)
            (out / "_sections.json").write_text(json.dumps(info, ensure_ascii=False, indent=2), encoding="utf-8")
            print(f"[capture] {len(info)} sections detected", file=sys.stderr)

            for s in info:
                name = s["name"]
                top = max(0, s["top"])
                h = s["height"]
                if h <= 0:
                    continue
                page.screenshot(
                    path=str(out / f"{name}.png"),
                    clip={"x": 0, "y": top, "width": args.width, "height": h},
                )
                print(f"  → {name}.png ({h}px)", file=sys.stderr)
            browser.close()
    finally:
        proc.terminate()
        proc.wait(timeout=3)
    print(f"[capture] OK -> {out}")


if __name__ == "__main__":
    main()
