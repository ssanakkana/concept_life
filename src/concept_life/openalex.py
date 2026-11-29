"""OpenAlex source adapter.

OpenAlex works use the same rough concept shape as Acemap (``display_name``,
``level``, ``score``, ``wikidata``), but IDs are URLs and the two taxonomies are
not interchangeable. This module only maps one source into the existing
``Paper`` / ``Concept`` contract; it never merges OpenAlex concepts into Acemap
series.
"""
from __future__ import annotations

import json
from dataclasses import replace
from pathlib import Path
from typing import Any

from .ingest import matches_domain
from .schema import Paper, parse_work


OPENALEX_PREFIX = "https://openalex.org/"


def _strip(value: object) -> str | None:
    text = str(value).strip() if value is not None else ""
    if not text:
        return None
    if text.startswith(OPENALEX_PREFIX):
        return text[len(OPENALEX_PREFIX) :]
    return text


def _normalize_doi(value: object) -> str | None:
    doi = _strip(value)
    if not doi:
        return None
    for prefix in ("https://doi.org/", "http://doi.org/", "doi:"):
        if doi.startswith(prefix):
            return doi[len(prefix) :]
    return doi


def normalize_openalex_work(work: dict[str, Any]) -> dict[str, Any]:
    """Copy a work and normalize IDs/DOIs without changing the source object."""
    normalized = dict(work)
    work_id = _strip(work.get("id"))
    normalized["id"] = f"openalex:{work_id}" if work_id else None
    normalized["doi"] = _normalize_doi(work.get("doi"))

    concepts = []
    for raw in work.get("concepts") or []:
        concept = dict(raw)
        concept_id = _strip(raw.get("id"))
        concept["id"] = f"openalex:{concept_id}" if concept_id else None
        concepts.append(concept)
    normalized["concepts"] = concepts
    return normalized


def parse_openalex_work(
    work: dict[str, Any],
    *,
    top_k: int = 10,
    min_level: int | None = 2,
    min_score: float | None = 0.0,
) -> Paper | None:
    return parse_work(
        normalize_openalex_work(work),
        top_k=top_k,
        min_level=min_level,
        min_score=min_score,
        source="openalex",
    )


def load_openalex(
    cache_dir: str | Path,
    *,
    top_k: int = 10,
    min_level: int | None = 2,
    min_score: float | None = 0.0,
    domain: str | None = None,
    keep_unknown_domain: bool = True,
    stoplist: set[str] | None = None,
) -> list[Paper]:
    """Read all ``*.json`` sample pages and deduplicate by OpenAlex work ID."""
    cache_dir = Path(cache_dir)
    by_id: dict[str, Paper] = {}
    stop = {name.lower() for name in stoplist} if stoplist else set()

    for path in sorted(cache_dir.glob("*.json")):
        try:
            data = json.loads(path.read_text(encoding="utf-8"))
        except (OSError, json.JSONDecodeError):
            continue
        for work in data.get("results") or []:
            paper = parse_openalex_work(
                work, top_k=top_k, min_level=min_level, min_score=min_score
            )
            if paper is None or paper.id in by_id:
                continue
            if not matches_domain(paper, domain, keep_unknown_domain):
                continue
            if stop:
                kept = tuple(
                    concept
                    for concept in paper.concepts
                    if concept.name.lower() not in stop
                )
                if not kept:
                    continue
                if len(kept) != len(paper.concepts):
                    paper = replace(paper, concepts=kept)
            by_id[paper.id] = paper

    return list(by_id.values())
