#!/usr/bin/env python3
"""M9: temporal link prediction on the concept co-occurrence graph.

Outputs:
  runs/m9/link_metrics.json
  data/processed/link_predictions_2020.csv
"""
from __future__ import annotations

import argparse
import csv
import json
import re
import sys
from collections import defaultdict
from pathlib import Path
from typing import Any

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from concept_life.config import load_config  # noqa: E402
from concept_life.link import (  # noqa: E402
    auc,
    average_precision,
    build_edge_support,
    build_graph,
    precision_at_k,
    predictor_scores,
    sample_negatives,
)


def normalize(text: str) -> str:
    return re.sub(r"[^a-z0-9]+", " ", text.lower()).strip()


def load_core_queries(path: Path) -> set[str]:
    data = json.loads(path.read_text(encoding="utf-8"))
    queries: list[str] = []
    for values in data.values():
        if isinstance(values, list):
            queries.extend(values)
    return {normalize(query) for query in queries}


def load_candidates(path: Path) -> dict[str, str]:
    nodes: dict[str, str] = {}
    with path.open(encoding="utf-8-sig") as handle:
        for row in csv.DictReader(handle):
            nodes[row["concept_id"]] = row["name"]
    return nodes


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
        "--communities",
        type=Path,
        default=ROOT / "data" / "processed" / "communities.csv",
    )
    parser.add_argument(
        "--papers", type=Path, default=ROOT / "data" / "processed" / "papers.jsonl"
    )
    parser.add_argument("--config", type=Path, default=ROOT / "configs" / "m9.json")
    parser.add_argument(
        "--core",
        action="store_true",
        help="restrict candidates to the clean CS query whitelist",
    )
    parser.add_argument(
        "--metrics", type=Path, default=ROOT / "runs" / "m9" / "link_metrics.json"
    )
    parser.add_argument(
        "--predictions",
        type=Path,
        default=ROOT / "data" / "processed" / "link_predictions_2020.csv",
    )
    args = parser.parse_args()

    config = load_config(args.config)
    link_config = config["link"]
    windows = [int(value) for value in link_config["windows"]]
    horizon = int(link_config["horizon_years"])
    eval_ks = [int(value) for value in link_config["eval_k"]]

    names = load_candidates(args.communities)
    if args.core:
        core = load_core_queries(ROOT / "configs" / "queries.json")
        names = {
            concept_id: name
            for concept_id, name in names.items()
            if normalize(name) in core
        }
    if not names:
        raise SystemExit("no candidate concepts after filtering")
    papers = load_papers(args.papers, set(names))
    if not papers:
        raise SystemExit("no papers after filtering to candidate concepts")

    per_window: dict[str, Any] = {}
    latest_scores: dict[str, list[float]] = {}
    latest_pairs: list[tuple[str, str]] = []
    latest_labels: list[int] = []
    latest_future: dict[tuple[str, str], int] = {}

    for year in windows:
        train_edges = build_edge_support(
            papers, year, min_support=int(link_config["min_support_train"])
        )
        future_edges = build_edge_support(
            papers,
            year + horizon,
            min_support=int(link_config["min_support_future"]),
            min_year=year,
        )
        graph = build_graph(train_edges)
        train_nodes = [node for node in graph.nodes if graph.degree(node) > 0]
        positives = [
            pair
            for pair in future_edges
            if pair not in train_edges
            and pair[0] in graph
            and pair[1] in graph
            and graph.degree(pair[0]) > 0
            and graph.degree(pair[1]) > 0
        ]
        forbidden = set(train_edges) | set(future_edges)
        negatives = sample_negatives(
            train_nodes,
            positives,
            forbidden,
            int(link_config["negative_ratio"]),
            int(link_config["seed"]) + year,
        )
        pairs = positives + negatives
        labels = [1] * len(positives) + [0] * len(negatives)
        scores = predictor_scores(
            graph, pairs, seed=int(link_config["seed"]) + year
        )

        predictors = {}
        for name, values in scores.items():
            predictors[name] = {
                "auc": round(auc(values, labels), 4),
                "ap": round(average_precision(values, labels), 4),
                **{
                    f"precision@{k}": round(precision_at_k(values, labels, k), 4)
                    for k in eval_ks
                },
            }

        per_window[str(year)] = {
            "train_nodes": graph.number_of_nodes(),
            "train_edges": graph.number_of_edges(),
            "future_edges": len(future_edges),
            "positives": len(positives),
            "negatives": len(negatives),
            "predictors": predictors,
        }
        if year == max(windows):
            latest_scores = scores
            latest_pairs = pairs
            latest_labels = labels
            latest_future = future_edges

    predictor_names = list(latest_scores)
    mean = {}
    for name in predictor_names:
        mean[name] = {
            key: round(
                float(np.mean([per_window[str(year)]["predictors"][name][key] for year in windows])),
                4,
            )
            for key in ["auc", "ap"] + [f"precision@{k}" for k in eval_ks]
        }
    best_predictor = max(mean, key=lambda name: mean[name]["auc"])

    latest_year = max(windows)
    order = np.argsort(-np.asarray(latest_scores[best_predictor]))[
        : int(link_config["top_k"])
    ]
    args.predictions.parent.mkdir(parents=True, exist_ok=True)
    with args.predictions.open("w", encoding="utf-8-sig", newline="") as handle:
        fields = [
            "rank", "source_id", "source_name", "target_id", "target_name",
            "score", "is_new_edge", "future_support",
        ]
        writer = csv.DictWriter(handle, fieldnames=fields)
        writer.writeheader()
        for rank, index in enumerate(order, 1):
            left, right = latest_pairs[index]
            writer.writerow(
                {
                    "rank": rank,
                    "source_id": left,
                    "source_name": names.get(left, left),
                    "target_id": right,
                    "target_name": names.get(right, right),
                    "score": round(float(latest_scores[best_predictor][index]), 6),
                    "is_new_edge": bool(latest_labels[index] == 1),
                    "future_support": latest_future.get(
                        tuple(sorted((left, right))), 0
                    ),
                }
            )

    metrics = {
        "windows": per_window,
        "mean": mean,
        "best_predictor": best_predictor,
        "latest_window": latest_year,
        "config": link_config,
    }
    args.metrics.parent.mkdir(parents=True, exist_ok=True)
    args.metrics.write_text(
        json.dumps(metrics, ensure_ascii=False, indent=2), encoding="utf-8"
    )

    print("mean metrics:")
    for name, row in sorted(mean.items(), key=lambda item: -item[1]["auc"]):
        print(
            f"  {name:<24} auc={row['auc']:.3f} ap={row['ap']:.3f} "
            + " ".join(f"{key}={value:.3f}" for key, value in row.items() if key.startswith("precision"))
        )
    print(f"best predictor: {best_predictor}")
    print(f"wrote {args.metrics}")
    print(f"wrote {args.predictions}")


if __name__ == "__main__":
    main()
