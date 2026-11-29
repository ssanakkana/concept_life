#!/usr/bin/env python3
"""M12: build three cumulative snapshots for the time-slider research map.

Outputs:
  data/processed/time_map_snapshots.json
"""
from __future__ import annotations

import argparse
import csv
import json
import sys
from collections import Counter
from pathlib import Path
from typing import Any

import networkx as nx

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from concept_life.community import detect_communities  # noqa: E402
from concept_life.config import load_config  # noqa: E402
from concept_life.link import build_edge_support, build_graph  # noqa: E402


def load_map_nodes(path: Path) -> dict[str, dict[str, Any]]:
    rows: dict[str, dict[str, Any]] = {}
    with path.open(encoding="utf-8-sig") as handle:
        for row in csv.DictReader(handle):
            rows[row["concept_id"]] = {
                "id": row["concept_id"],
                "name": row["name"],
                "community": int(row["community"]),
                "total": int(row["total_count"]),
                "x": float(row["x"]),
                "y": float(row["y"]),
            }
    return rows


def load_community_summary(path: Path) -> list[dict[str, Any]]:
    data = json.loads(path.read_text(encoding="utf-8"))
    return data["communities"]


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
            if ids:
                papers.append((year, ids))
    return papers


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--map-nodes",
        type=Path,
        default=ROOT / "data" / "processed" / "research_map_nodes.csv",
    )
    parser.add_argument(
        "--community-summary",
        type=Path,
        default=ROOT / "runs" / "m8" / "community_summary.json",
    )
    parser.add_argument(
        "--papers", type=Path, default=ROOT / "data" / "processed" / "papers.jsonl"
    )
    parser.add_argument("--config", type=Path, default=ROOT / "configs" / "m12.json")
    parser.add_argument(
        "--out",
        type=Path,
        default=ROOT / "data" / "processed" / "time_map_snapshots.json",
    )
    args = parser.parse_args()

    config = load_config(args.config)
    time_config = config["time_map"]
    years = [int(year) for year in time_config["years"]]
    min_support = int(time_config["min_support"])

    map_nodes = load_map_nodes(args.map_nodes)
    summaries = load_community_summary(args.community_summary)
    papers = load_papers(args.papers, set(map_nodes))

    layout = {
        concept_id: {"x": node["x"], "y": node["y"]}
        for concept_id, node in map_nodes.items()
    }
    snapshots: dict[str, Any] = {}
    for year in years:
        counts: Counter[str] = Counter()
        for paper_year, ids in papers:
            if paper_year <= year:
                counts.update(ids)
        support = build_edge_support(papers, year, min_support=min_support)
        graph = build_graph(support)
        graph.remove_nodes_from(list(nx.isolates(graph)))
        _mapping, communities, modularity = detect_communities(
            graph,
            resolution=float(time_config["louvain_resolution"]),
            seed=int(time_config["seed"]),
        )
        current = _mapping
        nodes = []
        for concept_id in graph.nodes:
            meta = map_nodes.get(concept_id)
            if not meta:
                continue
            nodes.append(
                {
                    "id": concept_id,
                    "name": meta["name"],
                    "x": meta["x"],
                    "y": meta["y"],
                    "community": int(current[concept_id]),
                    "stable": int(meta["community"]),
                    "size": int(counts.get(concept_id, 0)),
                    "degree": int(graph.degree(concept_id)),
                }
            )
        links = [
            {"source": left, "target": right, "support": int(data["weight"])}
            for left, right, data in graph.edges(data=True)
        ]
        snapshots[str(year)] = {
            "nodes": nodes,
            "links": links,
            "stats": {
                "year": year,
                "nodes": len(nodes),
                "edges": len(links),
                "communities": len(communities),
                "modularity": round(float(modularity), 4),
            },
        }

    payload = {
        "years": years,
        "layout": layout,
        "communities": summaries,
        "snapshots": snapshots,
        "config": time_config,
    }
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(
        json.dumps(payload, ensure_ascii=False), encoding="utf-8"
    )
    for year in years:
        stats = snapshots[str(year)]["stats"]
        print(
            f"{year}: nodes={stats['nodes']} edges={stats['edges']} "
            f"communities={stats['communities']} modularity={stats['modularity']}"
        )
    print(f"wrote {args.out}")


if __name__ == "__main__":
    main()
