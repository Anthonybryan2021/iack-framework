# Copyright 2026 Félix Antonio Cepeda
# SPDX-License-Identifier: Apache-2.0

"""Run state, pillar scores and pillar bands derived from a scored assessment.

These rules are shared by the metrics exporter and any other consumer, so every
part of IACK classifies a result the same way.
"""
from __future__ import annotations

from iack.domains import normalize_domain


def run_state(score: int, failed: int) -> str:
    """Overall run state from the 0-100 score and the number of failed metrics."""
    if failed == 0:
        return "Passed"
    if failed <= 2 and score >= 70:
        return "Review"
    return "Action Required"


def pillar_status(score: int | None) -> str:
    """Band for a 0-100 pillar score: good (85+), watch (70-84) or action (below 70)."""
    if score is None:
        return "not-measured"
    if score >= 85:
        return "good"
    if score >= 70:
        return "watch"
    return "action"


def pillar_scores(metric_results: list[dict]) -> dict[str, int]:
    """Score each pillar as the weighted average of all its metrics, on a 0-100 scale.

    Weights are taken from each metric and normalised within the pillar. If every
    metric in a pillar has weight 0, the plain average is used.
    """
    groups: dict[str, list[tuple[float, float]]] = {}
    for metric in metric_results:
        key = normalize_domain(metric["domain"])
        groups.setdefault(key, []).append((float(metric["score"]), float(metric["weight"])))

    scores: dict[str, int] = {}
    for key, items in groups.items():
        total_weight = sum(weight for _, weight in items)
        if total_weight > 0:
            value = sum(score * weight for score, weight in items) / total_weight
        else:
            value = sum(score for score, _ in items) / len(items)
        scores[key] = round(value * 100)
    return scores
