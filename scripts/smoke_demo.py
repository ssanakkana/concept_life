#!/usr/bin/env python3
"""Smoke-test every Streamlit page with AppTest.

Run inside the uv environment:
    uv run python scripts/smoke_demo.py
"""
from __future__ import annotations

import sys
from pathlib import Path

from streamlit.testing.v1 import AppTest

ROOT = Path(__file__).resolve().parents[1]
APP = ROOT / "src" / "concept_life" / "app.py"
PAGES = [
    "首页",
    "总览",
    "概念工作台",
    "研究版图",
    "预测与验证",
    "数据与方法",
]


def main() -> int:
    app = AppTest.from_file(str(APP), default_timeout=60)
    app.run()
    assert app.sidebar.radio[0].value == "首页"
    next(button for button in app.button if button.label == "从整张地图开始").click().run()
    assert not app.exception
    assert any("先看整张地图" in item.value for item in app.markdown)
    next(button for button in app.button if button.label == "下一步 · 十年里怎么变").click().run()
    assert any("十年里，社区是变多了" in item.value for item in app.markdown)
    next(button for button in app.button if button.label == "下一步 · 这张图不能告诉你什么").click().run()
    assert any("这张图不能告诉你什么" in item.value for item in app.markdown)
    next(button for button in app.button if button.label == "下一步 · 先挑一个社区").click().run()
    assert any("八个社区里，先挑哪一个" in item.value for item in app.markdown)
    next(button for button in app.button if button.label == "下一步 · 看它和谁相连").click().run()
    assert any("Transformer 和谁连在一起" in item.value for item in app.markdown)
    next(button for button in app.button if button.label == "下一步 · 看它的一生").click().run()
    assert any("Transformer 的一生" in item.value for item in app.markdown)
    next(button for button in app.button if button.label == "下一步 · 看关键年份怎么来").click().run()
    assert any("为什么是 2015、2019、2022" in item.value for item in app.markdown)
    next(button for button in app.button if button.label == "下一步 · 看同一个社区的两种命运").click().run()
    assert any("同一个社区，为什么命运不同" in item.value for item in app.markdown)
    next(button for button in app.button if button.label == "下一步 · 谁可能替代谁").click().run()
    assert any("谁可能替代谁" in item.value for item in app.markdown)
    next(button for button in app.button if button.label == "下一步 · 看预测怎么验证").click().run()
    assert any("这些预测，怎么证明不是碰运气" in item.value for item in app.markdown)
    next(button for button in app.button if button.label == "下一步 · 自由探索").click().run()
    assert any("现在，换你来看" in item.value for item in app.markdown)
    print("首页 B 十二拍: 0 exception(s)")
    next(button for button in app.button if button.label == "进入概念工作台").click().run()
    assert not app.exception
    assert app.sidebar.radio[0].value == "概念工作台"
    assert any("共现邻居" in item.value for item in app.caption)
    failures = 0
    for page in PAGES:
        app.sidebar.radio[0].set_value(page)
        app.run()
        errors = list(app.exception)
        print(f"{page}: {len(errors)} exception(s)")
        for error in errors:
            print(f"  {error.value}")
            failures += 1
    return 1 if failures else 0


if __name__ == "__main__":
    sys.exit(main())
