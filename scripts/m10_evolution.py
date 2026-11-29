#!/usr/bin/env python3
"""M10: community evolution across cumulative graph snapshots.

Outputs:
  data/processed/community_evolution.csv
  runs/m10/evolution_summary.json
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
from concept_life.evolution import match_communities  # noqa: E402
from concept_life.link import build_edge_support, build_graph  # noqa: E402


def load_candidates(path: Path) -> tuple[dict[str, str], dict[str, int]]:
    names: dict[str, str] = {}
    totals: dict[str, int] = {}
    with path.open(encoding="utf-8-sig") as handle:
        for row in csv.DictReader(handle):
            names[row["concept_id"]] = row["name"]
            totals[row["concept_id"]] = int(row["total_count"])
    return names, totals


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


def top_concepts(members: set[str], totals: dict[str, int], names: dict[str, str], k: int = 5) -> list[str]:
    ordered = sorted(members, key=lambda concept_id: -totals.get(concept_id, 0))
    return [names.get(concept_id, concept_id) for concept_id in ordered[:k]]


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--communities",
        type=Path,
        default=ROOT / "data" / "processed" / "communities.csv",
    )
    parser.add_argument(
        "--papers", type=Path, default=ROOT / "data" / "processed" / "papers.jsonl"
    )
    parser.add_argument("--config", type=Path, default=ROOT / "configs" / "m10.json")
    parser.add_argument(
        "--events",
        type=Path,
        default=ROOT / "data" / "processed" / "community_evolution.csv",
    )
    parser.add_argument(
        "--summary",
        type=Path,
        default=ROOT / "runs" / "m10" / "evolution_summary.json",
    )
    args = parser.parse_args()

    config = load_config(args.config)
    evolution_config = config["evolution"]
    snapshots = [int(year) for year in evolution_config["snapshots"]]
    threshold = float(evolution_config["match_threshold"])

    names, totals = load_candidates(args.communities)
    papers = load_papers(args.papers, set(names))

    snapshot_data: dict[int, dict[str, Any]] = {}
    for year in snapshots:
        support = build_edge_support(
            papers, year, min_support=int(evolution_config["min_support"])
        )
        graph = build_graph(support)
        isolates = list(nx.isolates(graph))
        graph.remove_nodes_from(isolates)
        _mapping, communities, modularity = detect_communities(
            graph,
            resolution=float(evolution_config["louvain_resolution"]),
            seed=int(evolution_config["seed"]),
        )
        snapshot_data[year] = {
            "graph": graph,
            "communities": communities,
            "modularity": modularity,
            "isolates": len(isolates),
            "support_edges": len(support),
        }

    rows: list[dict[str, Any]] = []
    transitions: dict[str, Any] = {}
    for previous_year, current_year in zip(snapshots, snapshots[1:]):
        previous = snapshot_data[previous_year]["communities"]
        current = snapshot_data[current_year]["communities"]
        previous_events, current_events, pairs = match_communities(
            previous, current, threshold
        )
        transition = f"{previous_year}->{current_year}"
        transitions[transition] = {
            "previous_communities": len(previous),
            "current_communities": len(current),
            "overlapping_pairs": len(pairs),
            "events": dict(
                Counter(
                    event["event"]
                    for event in previous_events + current_events
                )
            ),
        }
        for side, events, communities, year in (
            ("previous", previous_events, previous, previous_year),
            ("current", current_events, current, current_year),
        ):
            for event in events:
                members = communities[event["community"]]
                rows.append(
                    {
                        "transition": transition,
                        "side": side,
                        "snapshot": year,
                        "community": event["community"],
                        "event": event["event"],
                        "matched": ";".join(str(value) for value in event["matched"]),
                        "max_jaccard": round(event["max_jaccard"], 4),
                        "size": len(members),
                        "top_concepts": "、".join(top_concepts(members, totals, names)),
                    }
                )

    args.events.parent.mkdir(parents=True, exist_ok=True)
    with args.events.open("w", encoding="utf-8-sig", newline="") as handle:
        fields = [
            "transition", "side", "snapshot", "community", "event",
            "matched", "max_jaccard", "size", "top_concepts",
        ]
        writer = csv.DictWriter(handle, fieldnames=fields)
        writer.writeheader()
        writer.writerows(rows)

    summary = {
        "snapshots": {
            str(year): {
                "nodes": data["graph"].number_of_nodes(),
                "edges": data["graph"].number_of_edges(),
                "support_edges": data["support_edges"],
                "communities": len(data["communities"]),
                "modularity": round(float(data["modularity"]), 4),
                "removed_isolates": data["isolates"],
                "top_communities": [
                    {
                        "community": index,
                        "size": len(members),
                        "top_concepts": top_concepts(members, totals, names),
                    }
                    for index, members in enumerate(data["communities"][:8])
                ],
            }
            for year, data in snapshot_data.items()
        },
        "transitions": transitions,
        "config": evolution_config,
    }
    args.summary.parent.mkdir(parents=True, exist_ok=True)
    args.summary.write_text(
        json.dumps(summary, ensure_ascii=False, indent=2), encoding="utf-8"
    )

    print("snapshots:")
    for year, data in snapshot_data.items():
        print(
            f"  {year}: nodes={data['graph'].number_of_nodes()} "
            f"edges={data['graph'].number_of_edges()} "
            f"communities={len(data['communities'])} "
            f"modularity={float(data['modularity']):.3f}"
        )
    print("transitions:")
    for transition, data in transitions.items():
        print(f"  {transition}: {data['events']}")
    print(f"wrote {args.events}")
    print(f"wrote {args.summary}")


if __name__ == "__main__":
    main()
