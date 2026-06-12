"""video-carousel プリセットの build()。

入力（inputs.json）:
  videos: [{id, source, hash?, title, duration?, thumbnail?, link_url?, link_label?}, ...]
  headline?, subtitle?, cta_label?, cta_url?, auto_thumbnail?, section_id?

返り値: {"html": str, "css": str, "js": str, "assets": list[Path]}
"""
from __future__ import annotations

import re
import shutil
import sys
from pathlib import Path


def _render(tmpl_text: str, ctx: dict) -> str:
    """Jinja2 が無い環境向けの極軽量テンプレ展開 + Jinja2 があれば使う。"""
    try:
        from jinja2 import Template
        return Template(tmpl_text).render(**ctx)
    except ImportError:
        # 簡易 fallback (Jinja2 が無い場合)
        out = tmpl_text
        for k, v in ctx.items():
            if isinstance(v, (str, int, float)):
                out = re.sub(r"{{\s*" + re.escape(k) + r"\s*(\|[^}]+)?\s*}}", str(v), out)
        # for ループは jinja2 が必要
        return out


def build(inputs: dict, output_dir: Path) -> dict:
    here = Path(__file__).parent
    tmpl = (here / "section.html.tmpl").read_text(encoding="utf-8")
    css = (here / "section.css").read_text(encoding="utf-8")
    js = (here / "section.js").read_text(encoding="utf-8")

    # Default values
    ctx = {
        "headline": inputs.get("headline", ""),
        "subtitle": inputs.get("subtitle", ""),
        "cta_label": inputs.get("cta_label", ""),
        "cta_url": inputs.get("cta_url", ""),
        "section_id": inputs.get("section_id", "ws-archive"),
        "videos": inputs.get("videos", []),
    }

    # 動画サムネ自動生成（auto_thumbnail=True 且つ video.thumbnail 未指定）
    auto_thumb = inputs.get("auto_thumbnail", True)
    if auto_thumb:
        try:
            sys.path.insert(0, str(here))
            from thumbnail_picker import pick_thumbnails_for_videos  # type: ignore
            assets_dir = output_dir / "assets"
            assets_dir.mkdir(parents=True, exist_ok=True)
            videos_to_pick = [v for v in ctx["videos"] if not v.get("thumbnail")]
            if videos_to_pick:
                results = pick_thumbnails_for_videos(videos_to_pick, assets_dir)
                # write back the thumbnail path
                for v in ctx["videos"]:
                    if not v.get("thumbnail") and v["id"] in results:
                        v["thumbnail"] = f"./assets/{results[v['id']].name}"
        except Exception as e:
            print(f"[video-carousel] thumbnail auto pick failed: {e}", file=sys.stderr)
            print("[video-carousel] continuing with placeholders", file=sys.stderr)

    # Render HTML via Jinja2 (Jinja2 is required for the for-loop)
    try:
        from jinja2 import Template
        html = Template(tmpl).render(**ctx)
    except ImportError:
        raise RuntimeError("Jinja2 is required for video-carousel preset. pip install Jinja2")

    return {"html": html, "css": css, "js": js, "assets": []}
