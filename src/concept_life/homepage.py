"""Render the static B2 homepage as a self-contained Streamlit iframe.

The B2 prototype is the visual source of truth for the homepage: dark cards,
twelve beats, a fixed top nav and a bottom beat dock. Streamlit widgets cannot
reproduce that layout without a lot of custom DOM, so the prototype is inlined
(including its local images) and embedded as a rich HTML component.
"""
from __future__ import annotations

import base64
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
EXPERIMENTS = ROOT / "experiments"
HOMEPAGE = EXPERIMENTS / "homepage_b2.html"

ASSETS = (
    "map_dark.png",
    "ego_network.svg",
    "transformer_timeline_zoom.svg",
    "workbench_demo.png",
)


def _data_uri(path: Path) -> str:
    mime = "image/svg+xml" if path.suffix.lower() == ".svg" else "image/png"
    payload = base64.b64encode(path.read_bytes()).decode("ascii")
    return f"data:{mime};base64,{payload}"


def render_homepage_embed() -> str:
    html = HOMEPAGE.read_text(encoding="utf-8")
    for name in ASSETS:
        html = html.replace(f'src="{name}"', f'src="{_data_uri(EXPERIMENTS / name)}"')
    html = html.replace(
        'href="#beat-1-1">打开研究版图',
        'href="?workspace=研究版图" target="_top">打开研究版图',
    )
    html = html.replace(
        'href="#beat-3-1">进入概念工作台',
        'href="?workspace=概念工作台" target="_top">进入概念工作台',
    )
    html = html.replace("<title>Concept Life · 线性叙事 B2 · 十二拍导览</title>", "<title>Concept Life · 首页导览</title>")
    html = html.replace("静态原型 B2", "交互导览")
    return html
