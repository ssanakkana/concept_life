"""Community evolution across cumulative graph snapshots.

Communities have no stable ids across snapshots. We match them by Jaccard
overlap of their member sets, then label births, continuations, merges, splits
and deaths. The labels are descriptive: a "merge" means two earlier communities
share most of their members with one later community, not that the research
fields formally merged.
"""
from __future__ import annotations


def jaccard(left: set[str], right: set[str]) -> float:
    union = left | right
    return len(left & right) / len(union) if union else 0.0


def match_communities(
    previous: list[set[str]],
    current: list[set[str]],
    threshold: float = 0.15,
) -> tuple[list[dict], list[dict], list[tuple[int, int, float]]]:
    """Return (previous-side events, current-side events, overlapping pairs)."""
    pairs: list[tuple[int, int, float]] = []
    for previous_index, previous_members in enumerate(previous):
        for current_index, current_members in enumerate(current):
            score = jaccard(previous_members, current_members)
            if score >= threshold:
                pairs.append((previous_index, current_index, score))

    previous_matches: dict[int, list[tuple[int, float]]] = {
        index: [] for index in range(len(previous))
    }
    current_matches: dict[int, list[tuple[int, float]]] = {
        index: [] for index in range(len(current))
    }
    for previous_index, current_index, score in pairs:
        previous_matches[previous_index].append((current_index, score))
        current_matches[current_index].append((previous_index, score))

    previous_events = []
    for index, matches in previous_matches.items():
        if not matches:
            event = "death"
        elif len(matches) == 1:
            event = "continuation"
        else:
            event = "split"
        previous_events.append(
            {
                "community": index,
                "event": event,
                "matched": [match for match, _ in matches],
                "max_jaccard": max((score for _, score in matches), default=0.0),
            }
        )

    current_events = []
    for index, matches in current_matches.items():
        if not matches:
            event = "birth"
        elif len(matches) == 1:
            event = "continuation"
        else:
            event = "merge"
        current_events.append(
            {
                "community": index,
                "event": event,
                "matched": [match for match, _ in matches],
                "max_jaccard": max((score for _, score in matches), default=0.0),
            }
        )

    return previous_events, current_events, pairs
