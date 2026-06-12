"""Phase F: ローカル HTTP サーバを立ち上げ、Playwright で スマホ/PC スクショを撮る。"""
from __future__ import annotations

import argparse
import socket
import subprocess
import sys
import time
from pathlib import Path


def _wait_for_port(port: int, host: str = "127.0.0.1", timeout: float = 8.0) -> bool:
    end = time.time() + timeout
    while time.time() < end:
        try:
            with socket.create_connection((host, port), timeout=1):
                return True
        except OSError:
            time.sleep(0.2)
    return False


def serve_dir(root: Path, port: int = 8765):
    """root をルートとする HTTP サーバをバックグラウンドで起動。"""
    proc = subprocess.Popen(
        [sys.executable, "-m", "http.server", str(port), "--bind", "127.0.0.1", "-d", str(root)],
        stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
    )
    if not _wait_for_port(port):
        proc.kill()
        raise RuntimeError(f"http.server did not bind to {port}")
    return proc


def screenshot(page_path: str, out_dir: Path, port: int = 8765):
    from playwright.sync_api import sync_playwright  # type: ignore
    out_dir.mkdir(parents=True, exist_ok=True)
    url = f"http://127.0.0.1:{port}/{page_path}"
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)

        # Mobile
        ctx_m = browser.new_context(viewport={"width": 390, "height": 844}, device_scale_factor=1)
        page_m = ctx_m.new_page()
        page_m.add_init_script(
            """document.addEventListener('DOMContentLoaded', () => {
              const s = document.createElement('style');
              s.textContent = 'html,body{overflow-x:hidden !important;}';
              document.head.appendChild(s);
            });"""
        )
        page_m.goto(url, wait_until="domcontentloaded", timeout=20000)
        page_m.wait_for_timeout(2500)
        full_h = page_m.evaluate("Math.ceil(document.documentElement.scrollHeight)")
        page_m.set_viewport_size({"width": 390, "height": full_h})
        page_m.wait_for_timeout(500)
        mobile_path = out_dir / "preview_mobile.png"
        page_m.screenshot(path=str(mobile_path), clip={"x": 0, "y": 0, "width": 390, "height": full_h})
        print(f"[preview] mobile: {mobile_path}", file=sys.stderr)

        # PC
        ctx_p = browser.new_context(viewport={"width": 1280, "height": 900})
        page_p = ctx_p.new_page()
        page_p.goto(url, wait_until="domcontentloaded", timeout=20000)
        page_p.wait_for_timeout(2500)
        pc_path = out_dir / "preview_pc.png"
        page_p.screenshot(path=str(pc_path), full_page=True)
        print(f"[preview] pc: {pc_path}", file=sys.stderr)

        browser.close()


def main():
    parser = argparse.ArgumentParser(description="ローカルプレビュー（http.server + Playwrightスクショ）")
    parser.add_argument("--root", required=True, help="HTTP server のルート（mirror/ ディレクトリなど）")
    parser.add_argument("--page", required=True,
                        help="ルート相対のページパス。例: 'index_with_section.html'")
    parser.add_argument("--out", required=True, help="スクショ出力ディレクトリ")
    parser.add_argument("--port", type=int, default=8765)
    args = parser.parse_args()

    root = Path(args.root).resolve()
    out = Path(args.out).resolve()
    proc = serve_dir(root, port=args.port)
    try:
        screenshot(args.page, out, port=args.port)
    finally:
        proc.terminate()
        proc.wait(timeout=3)
    print(f"[preview] OK")


if __name__ == "__main__":
    main()
