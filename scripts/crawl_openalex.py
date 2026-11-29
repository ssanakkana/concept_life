#!/usr/bin/env python3
"""Crawl a year-stratified random sample of OpenAlex CS articles.

Sampling design:
  * Query OpenAlex ``group_by=publication_year`` for CS articles.
  * Allocate a 200k quota proportional to each year's article count.
  * For each year, call ``sample=200`` repeatedly. OpenAlex returns a fresh
    random set per call, so repeated calls approximate sampling without
    replacement after deduplication.
  * Save raw pages; parsing is a separate M0 step.

The default request cap stays around the free daily API budget. Pass
``--api-key`` or set ``OPENALEX_API_KEY`` for a larger cap.
"""
from __future__ import annotations

import argparse
import json
import os
import sys
import time
from collections import Counter
from pathlib import Path

import requests

ROOT = Path(__file__).resolve().parents[1]
API_URL = "https://api.openalex.org/works"
DEFAULT_SELECT = (
    "id,doi,title,display_name,publication_year,cited_by_count,"
    "concepts,topics,primary_topic,type,referenced_works_count"
)
USER_AGENT = "concept-life/0.1 (academic corpus sampling)"


def parse_years(value: str) -> list[int]:
    if "-" in value:
        start, end = value.split("-", 1)
        return list(range(int(start), int(end) + 1))
    return [int(part) for part in value.split(",") if part.strip()]


def allocate_quotas(counts: dict[int, int], target: int) -> dict[int, int]:
    """Allocate a proportional quota, capped by each year's available count."""
    total = sum(counts.values())
    if total <= target:
        return dict(sorted(counts.items()))
    raw = {year: target * count / total for year, count in counts.items()}
    quotas = {
        year: min(max(1, int(round(value, 0))), counts[year])
        if counts[year] > 0
        else 0
        for year, value in raw.items()
    }
    # Correct rounding drift without exceeding any year's population.
    while sum(quotas.values()) < target:
        candidates = [
            year for year in counts if quotas[year] < counts[year]
        ]
        if not candidates:
            break
        year = max(candidates, key=lambda item: raw[item] - quotas[item])
        quotas[year] += 1
    while sum(quotas.values()) > target:
        candidates = [year for year in counts if quotas[year] > 1]
        if not candidates:
            break
        year = max(candidates, key=lambda item: quotas[item] - raw[item])
        quotas[year] -= 1
    return dict(sorted(quotas.items()))


def fetch_year_counts(
    session: requests.Session,
    base_filter: str,
    years: list[int],
    timeout: float,
) -> dict[int, int]:
    params = {
        "filter": f"{base_filter},publication_year:{years[0]}-{years[-1]}",
        "group_by": "publication_year",
        "per-page": 200,
    }
    response = session.get(API_URL, params=params, timeout=timeout)
    response.raise_for_status()
    groups = response.json().get("group_by") or []
    counts = {
        int(group["key"]): int(group["count"])
        for group in groups
        if str(group.get("key", "")).isdigit()
    }
    return {year: counts.get(year, 0) for year in years}


def sample_page(
    session: requests.Session,
    year: int,
    base_filter: str,
    per_page: int,
    select: str,
    timeout: float,
    api_key: str | None,
    retries: int = 3,
) -> dict:
    params = {
        "filter": f"{base_filter},publication_year:{year}",
        "sample": per_page,
        "per-page": per_page,
        "select": select,
    }
    if api_key:
        params["api_key"] = api_key
    last_error: Exception | None = None
    for attempt in range(retries + 1):
        response = session.get(API_URL, params=params, timeout=timeout)
        if response.status_code == 429:
            raise RuntimeError("OpenAlex rate limit or daily budget exhausted")
        if response.status_code >= 500:
            last_error = RuntimeError(f"OpenAlex server error {response.status_code}")
            if attempt < retries:
                time.sleep(2**attempt)
                continue
        response.raise_for_status()
        return response.json()
    raise last_error or RuntimeError("OpenAlex request failed")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, default=ROOT / "data" / "raw" / "openalex")
    parser.add_argument("--target", type=int, default=200_000)
    parser.add_argument("--years", default="1990-2025")
    parser.add_argument("--per-page", type=int, default=200)
    parser.add_argument("--max-requests", type=int, default=1_000)
    parser.add_argument("--delay", type=float, default=0.2)
    parser.add_argument("--timeout", type=float, default=60.0)
    parser.add_argument("--retries", type=int, default=3)
    parser.add_argument(
        "--base-filter",
        default="primary_topic.field.id:17,type:article",
        help="OpenAlex filter without the publication_year clause",
    )
    parser.add_argument("--select", default=DEFAULT_SELECT)
    parser.add_argument("--api-key", default=os.environ.get("OPENALEX_API_KEY"))
    args = parser.parse_args()

    years = parse_years(args.years)
    args.out.mkdir(parents=True, exist_ok=True)
    session = requests.Session()
    session.headers.update({"User-Agent": USER_AGENT})

    counts_path = args.out / "year_counts.json"
    if counts_path.exists():
        counts = {int(k): int(v) for k, v in json.loads(counts_path.read_text()).items()}
    else:
        counts = fetch_year_counts(session, args.base_filter, years, args.timeout)
        counts_path.write_text(
            json.dumps({str(k): v for k, v in counts.items()}, indent=2),
            encoding="utf-8",
        )

    quotas = allocate_quotas(counts, args.target)
    (args.out / "quotas.json").write_text(
        json.dumps({str(k): v for k, v in quotas.items()}, indent=2),
        encoding="utf-8",
    )
    planned_requests = sum(
        (quota + args.per_page - 1) // args.per_page for quota in quotas.values()
    )
    print(f"years: {years[0]}-{years[-1]}")
    print(f"available: {sum(counts.values()):,}")
    print(f"target: {sum(quotas.values()):,}; planned requests: {planned_requests:,}")

    manifest_path = args.out / "manifest.jsonl"
    summary_path = args.out / "crawl_summary.json"
    seen_by_year: dict[int, set[str]] = {year: set() for year in years}
    sampled: Counter[int] = Counter()
    requests_used = 0
    failed = 0
    stopped = False
    started = time.time()

    for year in years:
        if stopped:
            break
        quota = quotas.get(year, 0)
        if quota <= 0:
            continue
        attempts = (quota + args.per_page - 1) // args.per_page
        for attempt in range(1, attempts + 1):
            path = args.out / f"year_{year}_{attempt:03d}.json"
            if path.exists():
                data = json.loads(path.read_text(encoding="utf-8"))
            else:
                if requests_used >= args.max_requests:
                    print(f"request cap reached at {year} attempt {attempt}")
                    stopped = True
                    break
                try:
                    data = sample_page(
                        session,
                        year,
                        args.base_filter,
                        args.per_page,
                        args.select,
                        args.timeout,
                        args.api_key,
                        args.retries,
                    )
                except Exception as exc:  # noqa: BLE001
                    failed += 1
                    print(f"failed {year} attempt {attempt}: {exc}")
                    if "rate limit" in str(exc).lower():
                        stopped = True
                    break
                path.write_text(json.dumps(data, ensure_ascii=False), encoding="utf-8")
                requests_used += 1
                with manifest_path.open("a", encoding="utf-8") as handle:
                    handle.write(
                        json.dumps(
                            {
                                "year": year,
                                "attempt": attempt,
                                "status": "fetched",
                                "count": len(data.get("results") or []),
                                "path": str(path),
                            },
                            ensure_ascii=False,
                        )
                        + "\n"
                    )
                time.sleep(args.delay)

            results = data.get("results") or []
            before = len(seen_by_year[year])
            for work in results:
                work_id = work.get("id")
                if work_id:
                    seen_by_year[year].add(work_id)
            sampled[year] += len(results)
            added = len(seen_by_year[year]) - before
            if len(seen_by_year[year]) >= quota or len(results) < args.per_page or added == 0:
                break

        print(
            f"{year}: quota={quota:,} sampled={sampled[year]:,} "
            f"unique={len(seen_by_year[year]):,}"
        )

    summary = {
        "years": years,
        "available": sum(counts.values()),
        "target": sum(quotas.values()),
        "planned_requests": planned_requests,
        "requests": requests_used,
        "files": len(list(args.out.glob("year_*.json"))),
        "failed": failed,
        "stopped": stopped,
        "sampled": sum(sampled.values()),
        "unique": sum(len(ids) for ids in seen_by_year.values()),
        "elapsed_sec": round(time.time() - started, 1),
        "by_year": {
            str(year): {
                "available": counts.get(year, 0),
                "quota": quotas.get(year, 0),
                "sampled": sampled.get(year, 0),
                "unique": len(seen_by_year[year]),
            }
            for year in years
        },
    }
    summary_path.write_text(
        json.dumps(summary, ensure_ascii=False, indent=2), encoding="utf-8"
    )
    print(json.dumps({k: summary[k] for k in ("requests", "failed", "unique", "elapsed_sec")}, indent=2))
    print(f"wrote {args.out}")


if __name__ == "__main__":
    sys.exit(main())
