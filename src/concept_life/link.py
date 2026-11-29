"""Link prediction on the concept co-occurrence graph.

Task: given the graph built from papers up to year T, rank concept pairs that
will become co-occurrence edges in T+1..T+horizon. Positives are future edges
above a support threshold; negatives are sampled non-edges. The split is
strictly temporal, so no future edge enters the training graph.
"""
from __future__ import annotations

import itertools
import random
from collections import defaultdict
from typing import Any, Iterable

import networkx as nx
import numpy as np


def build_edge_support(
    papers: list[tuple[int, list[str]]],
    max_year: int,
    *,
    min_support: int = 3,
    min_year: int | None = None,
) -> dict[tuple[str, str], int]:
    counts: dict[tuple[str, str], int] = defaultdict(int)
    for year, ids in papers:
        if year > max_year:
            continue
        if min_year is not None and year <= min_year:
            continue
        for left, right in itertools.combinations(ids, 2):
            counts[(left, right)] += 1
    return {pair: count for pair, count in counts.items() if count >= min_support}


def build_graph(edges: dict[tuple[str, str], int]) -> nx.Graph:
    graph = nx.Graph()
    for (left, right), weight in edges.items():
        graph.add_edge(left, right, weight=weight)
    return graph


def sample_negatives(
    nodes: Iterable[str],
    positives: list[tuple[str, str]],
    forbidden: set[tuple[str, str]],
    ratio: int,
    seed: int,
) -> list[tuple[str, str]]:
    target = len(positives) * ratio
    candidates = [
        pair
        for pair in itertools.combinations(sorted(nodes), 2)
        if pair not in forbidden
    ]
    rng = random.Random(seed)
    rng.shuffle(candidates)
    return candidates[:target]


def predictor_scores(
    graph: nx.Graph,
    pairs: list[tuple[str, str]],
    *,
    seed: int = 42,
) -> dict[str, list[float]]:
    scores: dict[str, list[float]] = {}
    scores["common_neighbors"] = [
        float(sum(1 for _ in nx.common_neighbors(graph, left, right)))
        for left, right in pairs
    ]
    predictors = [
        ("adamic_adar", nx.adamic_adar_index),
        ("resource_allocation", nx.resource_allocation_index),
        ("preferential_attachment", nx.preferential_attachment),
        ("jaccard", nx.jaccard_coefficient),
    ]
    for name, function in predictors:
        values = {
            tuple(sorted((left, right))): float(score)
            for left, right, score in function(graph, pairs)
        }
        scores[name] = [
            values.get(tuple(sorted((left, right))), 0.0)
            for left, right in pairs
        ]
    rng = random.Random(seed)
    scores["random"] = [rng.random() for _ in pairs]
    return scores


def auc(scores: list[float], labels: list[int]) -> float:
    labels_array = np.asarray(labels, dtype=int)
    positive = labels_array.sum()
    negative = len(labels_array) - positive
    if positive == 0 or negative == 0:
        return 0.5
    order = np.argsort(np.asarray(scores))
    ranks = np.empty(len(scores), dtype=float)
    ranks[order] = np.arange(1, len(scores) + 1)
    return float(
        (ranks[labels_array == 1].sum() - positive * (positive + 1) / 2)
        / (positive * negative)
    )


def average_precision(scores: list[float], labels: list[int]) -> float:
    labels_array = np.asarray(labels, dtype=int)
    positive = labels_array.sum()
    if positive == 0:
        return 0.0
    order = np.argsort(-np.asarray(scores))
    ordered = labels_array[order]
    cumulative = np.cumsum(ordered)
    precision = cumulative / np.arange(1, len(ordered) + 1)
    return float((precision * ordered).sum() / positive)


def precision_at_k(scores: list[float], labels: list[int], k: int) -> float:
    order = np.argsort(-np.asarray(scores))[:k]
    labels_array = np.asarray(labels)
    return float(labels_array[order].sum() / k)
