"""custom プリセット — inputs に直接書かれた html/css/js をそのまま返す。"""
from __future__ import annotations

from pathlib import Path


def build(inputs: dict, output_dir: Path) -> dict:
    return {
        "html": inputs.get("html", ""),
        "css": inputs.get("css", ""),
        "js": inputs.get("js", ""),
        "assets": [],
    }
