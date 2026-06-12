"""Phase A: 本番URLを wget でローカルミラー化する。

SPAでSSR HTMLが空の場合は Playwright フォールバックも用意。
"""
from __future__ import annotations

import argparse
import shutil
import subprocess
import sys
from pathlib import Path


UA = ("Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 "
      "(KHTML, like Gecko) Chrome/120.0 Safari/537.36")


def wget_mirror(url: str, dest: Path) -> Path:
    """wget で url + 全アセットを dest 配下にミラーリング。"""
    if shutil.which("wget") is None:
        raise RuntimeError("wget not found. Install with: brew install wget")
    dest.mkdir(parents=True, exist_ok=True)
    cmd = [
        "wget", "--no-check-certificate", "-p", "-k", "-K", "-E", "-nH",
        "--convert-links", "-e", "robots=off", "-U", UA, url,
    ]
    print(f"[mirror] $ {' '.join(cmd)} (cwd={dest})", file=sys.stderr)
    r = subprocess.run(cmd, cwd=str(dest), capture_output=True, text=True)
    if r.returncode != 0:
        print(r.stderr[-2000:], file=sys.stderr)
        raise RuntimeError("wget failed")
    return dest


def find_main_html(dest: Path) -> Path | None:
    """ミラーしたディレクトリから index.html を1つ拾う（深さ優先で最初に見つかったもの）。"""
    for p in dest.rglob("index.html"):
        return p
    # フォールバック: .html ファイルを1つ
    for p in dest.rglob("*.html"):
        return p
    return None


def playwright_fallback(url: str, dest: Path) -> Path:
    """SPA で wget だけでは描画されないケース。フルレンダー後のHTMLを取得。"""
    try:
        from playwright.sync_api import sync_playwright  # type: ignore
    except ImportError:
        raise RuntimeError("playwright not installed. Run: pip install playwright && playwright install chromium")

    dest.mkdir(parents=True, exist_ok=True)
    out_html = dest / "index.html"
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        page = browser.new_page()
        page.goto(url, wait_until="networkidle", timeout=30000)
        page.wait_for_timeout(2000)
        html = page.content()
        out_html.write_text(html, encoding="utf-8")
        browser.close()
    print(f"[mirror] playwright fallback wrote {out_html}", file=sys.stderr)
    return out_html


def main():
    parser = argparse.ArgumentParser(description="本番URLをローカルにミラー化")
    parser.add_argument("--url", required=True, help="ミラー対象URL")
    parser.add_argument("--out", required=True, help="出力ディレクトリ（mirror/ 配下に格納）")
    parser.add_argument("--fallback", action="store_true",
                        help="wget の結果がSPAで空なら Playwright で再取得")
    args = parser.parse_args()

    out_root = Path(args.out).resolve()
    mirror_dir = out_root / "mirror"
    wget_mirror(args.url, mirror_dir)

    main_html = find_main_html(mirror_dir)
    if main_html is None:
        print("[mirror] no html found, trying playwright fallback", file=sys.stderr)
        main_html = playwright_fallback(args.url, mirror_dir)

    if args.fallback:
        text = main_html.read_text(encoding="utf-8", errors="ignore")
        if len(text) < 500 or "<div id=\"__next\"></div>" in text or "<noscript>" not in text:
            # 簡易判定で SSR が空の可能性 → Playwright で再書き込み
            playwright_fallback(args.url, mirror_dir)

    print(f"[mirror] OK -> {mirror_dir} (main_html={main_html})")


if __name__ == "__main__":
    main()
