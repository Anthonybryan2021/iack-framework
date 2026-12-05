# Copyright 2026 Félix Antonio Cepeda
# SPDX-License-Identifier: Apache-2.0

"""Pre-registered analysis for IACK validation study 1 (see ../PROTOCOL.md).

Usage:
    python validation-study/analysis/analyze.py SUBMISSIONS_DIR [--output report.md]

SUBMISSIONS_DIR contains one folder per participant code, each with
assessment.json and pqc-inventory.json:

    submissions/P01/assessment.json
    submissions/P01/pqc-inventory.json

Only the Python standard library and the iack package are used.
"""
from __future__ import annotations

import argparse
import json
import statistics
import sys
from collections import Counter
from itertools import combinations
from pathlib import Path

from iack.metrics.model import score_assessment
from iack.metrics.pqc import classify_algorithm, compute_pqc_metrics
from iack.metrics.status import pillar_scores, pillar_status, run_state
from iack.validators.assessment_validator import validate_assessment

PASS_THRESHOLD = 0.7
SD_FLAG = 0.15
SPLIT_FLAG = 0.70
MIN_PARTICIPANTS = 5


# ---------------------------------------------------------------- statistics

def icc_2_1(matrix: list[list[float]]) -> float | None:
    """ICC(2,1): two-way random effects, absolute agreement, single rater.

    ``matrix`` has one row per subject (metric) and one column per rater.
    Shrout & Fleiss (1979). Returns None when it is undefined.
    """
    n = len(matrix)
    k = len(matrix[0]) if n else 0
    if n < 2 or k < 2 or any(len(row) != k for row in matrix):
        return None
    grand = sum(sum(row) for row in matrix) / (n * k)
    row_means = [sum(row) / k for row in matrix]
    col_means = [sum(matrix[i][j] for i in range(n)) / n for j in range(k)]
    ss_rows = k * sum((m - grand) ** 2 for m in row_means)
    ss_cols = n * sum((m - grand) ** 2 for m in col_means)
    ss_total = sum((x - grand) ** 2 for row in matrix for x in row)
    ss_error = ss_total - ss_rows - ss_cols
    ms_rows = ss_rows / (n - 1)
    ms_cols = ss_cols / (k - 1)
    ms_error = ss_error / ((n - 1) * (k - 1))
    denominator = ms_rows + (k - 1) * ms_error + k * (ms_cols - ms_error) / n
    if denominator == 0:
        return None
    return (ms_rows - ms_error) / denominator


def fleiss_kappa(counts: list[list[int]]) -> float | None:
    """Fleiss' kappa. ``counts[i][j]`` is how many raters put subject i in category j.

    Every subject must have the same number of raters. Returns None when it is
    undefined, for example when every rating falls in one category.
    """
    if not counts:
        return None
    raters = sum(counts[0])
    if raters < 2 or any(sum(row) != raters for row in counts):
        return None
    n = len(counts)
    p_j = [sum(row[j] for row in counts) / (n * raters) for j in range(len(counts[0]))]
    p_i = [(sum(c * c for c in row) - raters) / (raters * (raters - 1)) for row in counts]
    p_bar = sum(p_i) / n
    p_e = sum(p * p for p in p_j)
    if p_e == 1:
        return None
    return (p_bar - p_e) / (1 - p_e)


def jaccard(a: set, b: set) -> float:
    if not a and not b:
        return 1.0
    return len(a & b) / len(a | b)


def describe(values: list[float]) -> dict:
    ordered = sorted(values)
    quartiles = statistics.quantiles(ordered, n=4, method="inclusive") if len(ordered) > 1 else [ordered[0]] * 3
    return {
        "n": len(ordered),
        "mean": statistics.fmean(ordered),
        "sd": statistics.stdev(ordered) if len(ordered) > 1 else 0.0,
        "min": ordered[0],
        "max": ordered[-1],
        "range": ordered[-1] - ordered[0],
        "iqr": quartiles[2] - quartiles[0],
    }


def label_icc(value: float | None) -> str:
    if value is None:
        return "undefined"
    if value < 0.5:
        return "poor"
    if value < 0.75:
        return "moderate"
    if value <= 0.9:
        return "good"
    return "excellent"


def label_kappa(value: float | None) -> str:
    if value is None:
        return "undefined"
    if value < 0:
        return "poor (below chance)"
    if value <= 0.20:
        return "slight"
    if value <= 0.40:
        return "fair"
    if value <= 0.60:
        return "moderate"
    if value <= 0.80:
        return "substantial"
    return "almost perfect"


# ---------------------------------------------------------------- loading

def load_submissions(folder: Path) -> tuple[dict, list[str]]:
    """Return ({code: {"assessment": ..., "inventory": ...}}, [exclusion notes])."""
    submissions, notes = {}, []
    for participant in sorted(p for p in folder.iterdir() if p.is_dir()):
        assessment_path = participant / "assessment.json"
        if not assessment_path.exists():
            notes.append(f"{participant.name}: excluded, no assessment.json")
            continue
        assessment = json.loads(assessment_path.read_text(encoding="utf-8-sig"))
        errors = validate_assessment(assessment)
        if errors:
            notes.append(f"{participant.name}: excluded, assessment fails validation ({len(errors)} errors)")
            continue
        inventory_path = participant / "pqc-inventory.json"
        inventory = None
        if inventory_path.exists():
            inventory = json.loads(inventory_path.read_text(encoding="utf-8-sig"))
        else:
            notes.append(f"{participant.name}: no pqc-inventory.json, part 2 skipped")
        submissions[participant.name] = {"assessment": assessment, "inventory": inventory}
    return submissions, notes


# ---------------------------------------------------------------- analysis

def analyse_part1(submissions: dict) -> dict:
    codes = sorted(submissions)
    by_metric: dict[str, dict[str, dict]] = {}
    domains: dict[str, str] = {}
    for code in codes:
        for metric in submissions[code]["assessment"]["metrics"]:
            by_metric.setdefault(metric["metric_id"], {})[code] = metric
            domains[metric["metric_id"]] = metric["domain"]

    metric_ids = sorted(m for m, ratings in by_metric.items() if len(ratings) == len(codes))
    per_metric = {}
    for metric_id in metric_ids:
        scores = [float(by_metric[metric_id][c]["score"]) for c in codes]
        evidence_sets = [set(by_metric[metric_id][c].get("evidence", [])) for c in codes]
        passes = sum(score >= PASS_THRESHOLD for score in scores)
        overlap = [jaccard(a, b) for a, b in combinations(evidence_sets, 2)]
        stats = describe(scores)
        majority_share = max(passes, len(codes) - passes) / len(codes)
        per_metric[metric_id] = {
            **stats,
            "domain": domains[metric_id],
            "pass_count": passes,
            "evidence_jaccard": statistics.fmean(overlap) if overlap else None,
            "evidence_cited": Counter(e for s in evidence_sets for e in s),
            "flagged": stats["sd"] > SD_FLAG or majority_share < SPLIT_FLAG,
        }

    matrix = [[float(by_metric[m][c]["score"]) for c in codes] for m in metric_ids]
    kappa_counts = [[per_metric[m]["pass_count"], len(codes) - per_metric[m]["pass_count"]] for m in metric_ids]

    states, bands = Counter(), {}
    per_participant = {}
    for code in codes:
        result = score_assessment(submissions[code]["assessment"])
        overall = round(result["overall_weighted_score"] * 100)
        state = run_state(overall, result["metrics_failed"])
        pillars = pillar_scores(result["metric_results"])
        states[state] += 1
        for pillar, score in pillars.items():
            bands.setdefault(pillar, Counter())[pillar_status(score)] += 1
        per_participant[code] = {"score": overall, "state": state, "pillars": pillars}

    icc = icc_2_1(matrix) if len(codes) >= 2 else None
    kappa = fleiss_kappa(kappa_counts) if len(codes) >= 2 else None
    return {
        "participants": codes,
        "per_metric": per_metric,
        "icc": icc,
        "kappa": kappa,
        "states": states,
        "bands": bands,
        "per_participant": per_participant,
    }


def analyse_part2(submissions: dict) -> dict:
    results, assets_per_inventory, errors = {}, [], {}
    judgements: dict[tuple[str, str, str], list[tuple[float | None, float | None]]] = {}
    for code, submission in sorted(submissions.items()):
        inventory = submission["inventory"]
        if inventory is None:
            continue
        try:
            metrics = compute_pqc_metrics(inventory, weight=0.1)
        except ValueError as exc:
            errors[code] = str(exc)
            continue
        results[code] = {m["metric_id"]: m["score"] for m in metrics}
        assets_per_inventory.append(len(inventory["assets"]))
        for asset in inventory["assets"]:
            key = (asset["system"], classify_algorithm(asset["algorithm"]) or "?", asset["use"])
            judgements.setdefault(key, []).append(
                (asset.get("data_shelf_life_years"), asset.get("migration_time_years"))
            )

    per_pqc_metric = {}
    for metric_id in ("KM-PQC-01", "KM-PQC-02", "KM-PQC-03"):
        values = [r[metric_id] for r in results.values()]
        if values:
            per_pqc_metric[metric_id] = describe(values)
    return {
        "participants": sorted(results),
        "per_metric": per_pqc_metric,
        "assets": describe(assets_per_inventory) if assets_per_inventory else None,
        "judgements": judgements,
        "errors": errors,
    }


# ---------------------------------------------------------------- report

def fmt(value: float | None, digits: int = 2) -> str:
    return "n/a" if value is None else f"{value:.{digits}f}"


def render(part1: dict, part2: dict, notes: list[str]) -> str:
    n = len(part1["participants"])
    lines = ["# IACK validation study 1: results", ""]
    if n < MIN_PARTICIPANTS:
        lines += [(f"> **Preliminary:** {n} complete submissions, below the minimum of {MIN_PARTICIPANTS} "
                   "set in the protocol. Do not draw conclusions."), ""]
    lines += [f"Complete submissions: **{n}**.", ""]
    if notes:
        lines += ["Exclusions and notes:", ""] + [f"- {note}" for note in notes] + [""]

    lines += ["## Part 1: metric scores", "",
              (f"- **ICC(2,1):** {fmt(part1['icc'])} ({label_icc(part1['icc'])}). "
               "With 8 metrics, treat this as imprecise."),
              (f"- **Fleiss' kappa (pass/fail at {PASS_THRESHOLD}):** {fmt(part1['kappa'])} "
               f"({label_kappa(part1['kappa'])})"), ""]
    lines += ["| Metric | Pillar | Mean | SD | Min | Max | IQR | Pass | Evidence overlap | Flag |",
              "|---|---|---|---|---|---|---|---|---|---|"]
    for metric_id, s in part1["per_metric"].items():
        flag = "⚠️ needs clearer guidance" if s["flagged"] else ""
        lines.append(f"| {metric_id} | {s['domain']} | {fmt(s['mean'])} | {fmt(s['sd'])} | {fmt(s['min'])} | "
                     f"{fmt(s['max'])} | {fmt(s['iqr'])} | {s['pass_count']}/{s['n']} | "
                     f"{fmt(s['evidence_jaccard'])} | {flag} |")
    lines += ["", (f"Flag rule (fixed in advance): SD above {SD_FLAG}, or a pass/fail split closer than "
                   f"{int(SPLIT_FLAG * 100)}/{int((1 - SPLIT_FLAG) * 100)}."), ""]

    state, count = part1["states"].most_common(1)[0] if part1["states"] else ("n/a", 0)
    lines += ["### Run state and pillar bands", "",
              (f"- Most common run state: **{state}**, reached by {count} of {n} assessors "
               f"({fmt(100 * count / n if n else None, 0)}%). All states: {dict(part1['states'])}."), ""]
    lines += ["| Pillar | Most common band | Share | All bands |", "|---|---|---|---|"]
    for pillar, counter in sorted(part1["bands"].items()):
        band, c = counter.most_common(1)[0]
        lines.append(f"| {pillar} | {band} | {c}/{n} | {dict(counter)} |")

    lines += ["", "## Part 2: post-quantum inventory", ""]
    if part2["errors"]:
        lines += ["Inventories rejected by `iack-pqc`:", ""] + \
                 [f"- {code}: {error}" for code, error in part2["errors"].items()] + [""]
    if part2["assets"]:
        a = part2["assets"]
        lines += [f"Assets per inventory: min {a['min']:.0f}, mean {a['mean']:.1f}, max {a['max']:.0f}.", ""]
    lines += ["| Metric | Mean | SD | Min | Max |", "|---|---|---|---|---|"]
    for metric_id, s in part2["per_metric"].items():
        lines.append(f"| {metric_id} | {fmt(s['mean'])} | {fmt(s['sd'])} | {fmt(s['min'])} | {fmt(s['max'])} |")
    lines += ["", "### Asset judgements", "",
              "| System | Category | Use | Recorded by | Shelf life (min to max) | Migration (min to max) |",
              "|---|---|---|---|---|---|"]
    for (system, category, use), values in sorted(part2["judgements"].items()):
        shelf = [v[0] for v in values if v[0] is not None]
        migration = [v[1] for v in values if v[1] is not None]
        shelf_range = f"{min(shelf)} to {max(shelf)}" if shelf else "n/a"
        migration_range = f"{min(migration)} to {max(migration)}" if migration else "n/a"
        lines.append(f"| {system} | {category} | {use} | {len(values)} | {shelf_range} | {migration_range} |")
    return "\n".join(lines) + "\n"


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Analyse IACK validation study 1 submissions.")
    parser.add_argument("submissions", help="folder with one sub-folder per participant")
    parser.add_argument("--output", help="write the report to this file")
    args = parser.parse_args(argv)

    folder = Path(args.submissions)
    if not folder.is_dir():
        print(f"Not a folder: {folder}")
        return 1
    submissions, notes = load_submissions(folder)
    if len(submissions) < 2:
        print("At least 2 valid submissions are needed.")
        return 1
    report = render(analyse_part1(submissions), analyse_part2(submissions), notes)
    if args.output:
        Path(args.output).write_text(report, encoding="utf-8")
        print(f"Wrote: {args.output}")
    else:
        print(report)
    return 0


if __name__ == "__main__":
    sys.exit(main())
