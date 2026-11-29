"""Time-aware query expansion.

For a query concept and a year, build the co-occurrence graph from a short
window ending at that year and rank its neighbours by PMI. The same query gets
different expansions in different eras, which is the preprocessing step a
search engine could use before ranking papers.
"""
from __future__ import annotations

import itertools
import math
import re
from collections import Counter, defaultdict
from typing import Any


def normalize(text: str) -> str:
    text = (text or "").strip().lower()
    text = re.sub(r"[^a-z0-9]+", " ", text)
    return re.sub(r"\s+", " ", text).strip()


def build_era_graph(
    papers: list[tuple[int, list[str]]],
    start_year: int,
    end_year: int,
    *,
    min_support: int = 3,
) -> tuple[dict[tuple[str, str], int], dict[str, int]]:
    support: dict[tuple[str, str], int] = defaultdict(int)
    counts: Counter[str] = Counter()
    for year, ids in papers:
        if year < start_year or year > end_year:
            continue
        counts.update(ids)
        for left, right in itertools.combinations(ids, 2):
            support[(left, right)] += 1
    return (
        {pair: value for pair, value in support.items() if value >= min_support},
        dict(counts),
    )


def pmi(
    support: int, count_left: int, count_right: int, total_papers: int
) -> float:
    if support <= 0 or count_left <= 0 or count_right <= 0 or total_papers <= 0:
        return 0.0
    pair_probability = support / total_papers
    left_probability = count_left / total_papers
    right_probability = count_right / total_papers
    return math.log(
        (pair_probability + 1e-12) / (left_probability * right_probability)
    )


def top_neighbors(
    query_id: str,
    support: dict[tuple[str, str], int],
    counts: dict[str, int],
    total_papers: int,
    names: dict[str, str],
    top_k: int = 10,
) -> list[dict[str, Any]]:
    rows = []
    for (left, right), pair_support in support.items():
        if left == query_id:
            other = right
        elif right == query_id:
            other = left
        else:
            continue
        rows.append(
            {
                "id": other,
                "name": names.get(other, other),
                "support": pair_support,
                "pmi": round(
                    pmi(
                        pair_support,
                        counts.get(query_id, 0),
                        counts.get(other, 0),
                        total_papers,
                    ),
                    4,
                ),
            }
        )
    rows.sort(key=lambda row: (-row["pmi"], -row["support"]))
    return rows[:top_k]


def find_concept(query: str, names: dict[str, str]) -> str | None:
    needle = normalize(query)
    if not needle:
        return None
    for concept_id, name in names.items():
        if normalize(name) == needle:
            return concept_id
    query_tokens = set(needle.split())
    best_id: str | None = None
    best_score = 0.0
    for concept_id, name in names.items():
        tokens = set(normalize(name).split())
        if not tokens:
            continue
        score = len(query_tokens & tokens) / max(1, len(query_tokens | tokens))
        if score > best_score:
            best_score = score
            best_id = concept_id
    return best_id if best_score >= 0.8 else None
