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
    assert app.sidebar.radio[0].value == "首页"
    assert any('data-mode="preview"' in item.proto.srcdoc for item in app.get("iframe"))
    assert any(item.value == "先看整张地图：研究是怎么聚成社区的" for item in app.title)
    next(button for button in app.button if button.label == "下一步 · 放大到一个概念").click().run()
    assert not app.exception
    assert any(item.value == "Transformer 和谁一起出现？" for item in app.title)
    next(button for button in app.button if button.label == "下一步 · 看它的一生").click().run()
    assert not app.exception
    assert any(item.value == "Transformer 是什么时候受到关注的？" for item in app.title)
    next(button for button in app.button if button.label == "下一步 · 看替代与预测").click().run()
    assert not app.exception
    assert any(item.value == "宏观结构，能不能解释微观命运？" for item in app.title)
    assert any(item.value == "候选替代" for item in app.subheader)
    next(button for button in app.button if button.label == "下一步 · 自由探索").click().run()
    assert not app.exception
    assert any(item.value == "现在，换你来看。" for item in app.title)
    print("首页 B 线性叙事: 0 exception(s)")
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
