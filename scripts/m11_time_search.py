#!/usr/bin/env python3
"""M11: time-aware query expansion across eras.

Outputs:
  data/processed/time_aware_expansions.json
"""
from __future__ import annotations

import argparse
import csv
import json
import sys
from collections import Counter
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from concept_life.config import load_config  # noqa: E402
from concept_life.time_search import (  # noqa: E402
    build_era_graph,
    find_concept,
    top_neighbors,
)


def load_concepts(path: Path) -> tuple[dict[str, str], dict[str, int]]:
    names: dict[str, str] = {}
    counts: Counter[str] = Counter()
    with path.open(encoding="utf-8-sig") as handle:
        for row in csv.DictReader(handle):
            concept_id = row["concept_id"]
            names[concept_id] = row["name"]
            counts[concept_id] += int(row["count"])
    return names, dict(counts)


def load_totals(path: Path) -> dict[int, int]:
    totals: dict[int, int] = {}
    with path.open(encoding="utf-8-sig") as handle:
        for row in csv.DictReader(handle):
            totals[int(row["year"])] = int(row["papers"])
    return totals


def load_papers(path: Path, candidate_ids: set[str]) -> list[tuple[int, list[str]]]:
    papers: list[tuple[int, list[str]]] = []
    with path.open(encoding="utf-8") as handle:
        for line in handle:
            line = line.strip()
            if not line:
                continue
            paper = json.loads(line)
            year = paper.get("year")
            if not isinstance(year, int):
                continue
            ids = sorted(
                {
                    concept["id"]
                    for concept in paper.get("concepts") or []
                    if concept.get("id") in candidate_ids
                }
            )
            if len(ids) >= 2:
                papers.append((year, ids))
    return papers


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--series", type=Path, default=ROOT / "data" / "processed" / "concept_series.csv"
    )
    parser.add_argument(
        "--totals", type=Path, default=ROOT / "runs" / "m1" / "report" / "year_histogram.csv"
    )
    parser.add_argument(
        "--papers", type=Path, default=ROOT / "data" / "processed" / "papers.jsonl"
    )
    parser.add_argument("--config", type=Path, default=ROOT / "configs" / "m11.json")
    parser.add_argument(
        "--out",
        type=Path,
        default=ROOT / "data" / "processed" / "time_aware_expansions.json",
    )
    args = parser.parse_args()

    config = load_config(args.config)
    time_config = config["time_search"]
    years = [int(value) for value in time_config["years"]]
    window = int(time_config["window_years"])

    names, counts = load_concepts(args.series)
    candidates = {
        concept_id
        for concept_id, count in counts.items()
        if count >= int(time_config["min_total_count"])
    }
    ordered = sorted(candidates, key=lambda concept_id: (-counts[concept_id], concept_id))
    names = {concept_id: names[concept_id] for concept_id in ordered}
    totals = load_totals(args.totals)
    papers = load_papers(args.papers, candidates)

    output: dict[str, Any] = {
        "years": years,
        "window_years": window,
        "config": time_config,
        "queries": {},
    }
    for query in time_config["demo_queries"]:
        concept_id = find_concept(query, names)
        entry: dict[str, Any] = {"concept_id": concept_id, "years": {}}
        if concept_id is not None:
            for year in years:
                start = year - window + 1
                support, graph_counts = build_era_graph(
                    papers, start, year, min_support=int(time_config["min_support"])
                )
                total_papers = sum(totals.get(value, 0) for value in range(start, year + 1))
                entry["years"][str(year)] = {
                    "window": [start, year],
                    "neighbors": top_neighbors(
                        concept_id,
                        support,
                        graph_counts,
                        total_papers,
                        names,
                        top_k=int(time_config["top_k"]),
                    ),
                }
        output["queries"][query] = entry

    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(
        json.dumps(output, ensure_ascii=False, indent=2), encoding="utf-8"
    )

    for query, entry in output["queries"].items():
        if entry["concept_id"] is None:
            print(f"{query}: no concept match")
            continue
        first = entry["years"].get(str(years[0]), {}).get("neighbors", [])[:3]
        last = entry["years"].get(str(years[-1]), {}).get("neighbors", [])[:3]
        print(
            f"{query}: {years[0]}={[row['name'] for row in first]}  "
            f"{years[-1]}={[row['name'] for row in last]}"
        )
    print(f"wrote {args.out}")


if __name__ == "__main__":
    main()
