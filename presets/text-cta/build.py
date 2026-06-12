"""text-cta プリセット build() — 動画も画像も使わないシンプル版。"""
from __future__ import annotations

from pathlib import Path


def build(inputs: dict, output_dir: Path) -> dict:
    here = Path(__file__).parent
    tmpl = (here / "section.html.tmpl").read_text(encoding="utf-8")
    css = (here / "section.css").read_text(encoding="utf-8")

    ctx = {
        "section_id": inputs.get("section_id", "tc-banner"),
        "headline": inputs.get("headline", ""),
        "subtitle": inputs.get("subtitle", ""),
        "cta_label": inputs.get("cta_label", ""),
        "cta_url": inputs.get("cta_url", "#"),
    }

    try:
        from jinja2 import Template
        html = Template(tmpl).render(**ctx)
    except ImportError:
        raise RuntimeError("Jinja2 is required. pip install Jinja2")

    # アクセントカラーを CSS 変数経由で上書き
    accent = inputs.get("accent_color")
    if accent:
        css = f":root {{ --tc-accent-override: {accent}; }}\n" + css

    return {"html": html, "css": css, "js": "", "assets": []}
