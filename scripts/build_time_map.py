#!/usr/bin/env python3
"""Build standalone HTML files for the time-slider research map.

Run after scripts/m12_time_map.py:
    uv run python scripts/build_time_map.py
"""
from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from concept_life.research_map import render_time_map_html  # noqa: E402

SNAPSHOTS = ROOT / "data" / "processed" / "time_map_snapshots.json"
INTERACTIVE = ROOT / "experiments" / "time_map_interactive.html"
STANDALONE = ROOT / "experiments" / "time_map_standalone.html"


def main() -> None:
    interactive = render_time_map_html(SNAPSHOTS)
    INTERACTIVE.write_text(interactive, encoding="utf-8")
    standalone = render_time_map_html(SNAPSHOTS, inline_d3=True)
    STANDALONE.write_text(standalone, encoding="utf-8")
    print(f"wrote {INTERACTIVE} ({len(interactive) / 1024:.1f} KB)")
    print(f"wrote {STANDALONE} ({len(standalone) / 1024:.1f} KB)")


if __name__ == "__main__":
    main()
