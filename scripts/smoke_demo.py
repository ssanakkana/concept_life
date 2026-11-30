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
    next(button for button in app.button if button.label == "看研究版图示例").click().run()
    assert not app.exception
    assert app.sidebar.radio[0].value == "首页"
    year = app.button_group(key="guide_map_year")
    assert year.value == 2018
    year.set_value(2020).run()
    assert not app.exception
    assert any("语言模型**（42 篇）" in item.value for item in app.markdown)
    next(button for button in app.button if button.label == "返回首页").click().run()
    next(button for button in app.button if button.label == "看研究版图示例").click().run()
    assert app.button_group(key="guide_map_year").value == 2018
    next(button for button in app.button if button.label == "打开完整时间地图").click().run()
    assert not app.exception
    assert app.sidebar.radio[0].value == "研究版图"
    assert any("拖动地图上的年份滑块" in item.value for item in app.caption)
    print("首页研究版图示例: 0 exception(s)")
    app.sidebar.radio[0].set_value("首页").run()
    next(button for button in app.button if button.label == "带我看一个例子").click().run()
    assert not app.exception
    next(button for button in app.button if button.label == "下一步 · 看研究版图").click().run()
    assert not app.exception
    assert app.button_group(key="guide_map_year").value == 2018
    next(button for button in app.button if button.label == "下一步 · 看预测怎么验证").click().run()
    assert not app.exception
    assert any(button.label == "换个概念" for button in app.button)
    assert any(expander.label == "揭晓后来发生了什么" for expander in app.expander)
    print("三步引导: 0 exception(s)")
    next(button for button in app.button if button.label == "打开概念工作台").click().run()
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
