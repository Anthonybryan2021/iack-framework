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
DISAGREEMENT = 0.15  # pairwise score difference treated as a disagreement (Amendment 1)
EVIDENCE_LEVELS = ("declarative", "documented", "observed", "tested")
COVERAGE_LEVELS = ("observed", "tested")  # levels that must state their scope (Amendment 3)
LEVEL_CAPS = {"declarative": 0.25, "documented": 0.5, "observed": 0.75, "tested": 1.0}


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
        return "poor, below chance"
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
        "evidence_levels": analyse_evidence_levels(by_metric, metric_ids, codes),
    }


def scope_of(metric: dict) -> tuple[int, str] | None:
    """Amendment 3: the (in_scope, unit) an assessor counted, or None if not given or not valid."""
    if metric.get("evidence_level") not in COVERAGE_LEVELS:
        return None
    coverage = metric.get("coverage")
    if not isinstance(coverage, dict):
        return None
    in_scope, unit = coverage.get("in_scope"), coverage.get("unit")
    if not isinstance(in_scope, int) or isinstance(in_scope, bool) or not isinstance(unit, str):
        return None
    return in_scope, unit.strip().lower()


def analyse_evidence_levels(by_metric: dict, metric_ids: list[str], codes: list[str]) -> dict:
    """Amendment 1: agreement on evidence level, scores above the cap, and disagreement sources."""
    levels = {
        m: {c: by_metric[m][c].get("evidence_level") for c in codes} for m in metric_ids
    }
    valid = {m: {c: lv for c, lv in levels[m].items() if lv in EVIDENCE_LEVELS} for m in metric_ids}

    counts = {m: Counter(valid[m].values()) for m in metric_ids}
    complete = [m for m in metric_ids if len(valid[m]) == len(codes)]
    kappa_counts = [[counts[m][lv] for lv in EVIDENCE_LEVELS] for m in complete]

    above_cap = []
    for m in metric_ids:
        for code, level in valid[m].items():
            score = float(by_metric[m][code]["score"])
            if score > LEVEL_CAPS[level] + 1e-9:
                above_cap.append((code, m, score, level, LEVEL_CAPS[level]))

    scopes = {m: {c: scope_of(by_metric[m][c]) for c in valid[m]} for m in metric_ids}
    level_disagreements = judgement_disagreements = scope_disagreements = 0
    for m in metric_ids:
        for a, b in combinations(sorted(valid[m]), 2):
            diff = abs(float(by_metric[m][a]["score"]) - float(by_metric[m][b]["score"]))
            if diff > DISAGREEMENT:
                if valid[m][a] != valid[m][b]:
                    level_disagreements += 1
                elif scopes[m][a] and scopes[m][b] and scopes[m][a] != scopes[m][b]:
                    scope_disagreements += 1
                else:
                    judgement_disagreements += 1

    return {
        "counts": counts,
        "missing": sum(len(codes) - len(valid[m]) for m in metric_ids),
        "kappa": fleiss_kappa(kappa_counts) if len(complete) >= 1 and len(codes) >= 2 else None,
        "kappa_metrics": len(complete),
        "above_cap": above_cap,
        "level_disagreements": level_disagreements,
        "judgement_disagreements": judgement_disagreements,
        "scope_disagreements": scope_disagreements,
        "scopes": {m: Counter(s for s in scopes[m].values() if s) for m in metric_ids},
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


def render_evidence_levels(levels: dict) -> list[str]:
    lines = ["### Evidence levels (Amendment 1)", "",
             (f"- **Fleiss' kappa on evidence level:** {fmt(levels['kappa'])} "
              f"({label_kappa(levels['kappa'])}), over {levels['kappa_metrics']} metrics where every "
              "assessor recorded a valid level."),
             f"- Missing or invalid `evidence_level` values: {levels['missing']}.", ""]
    scope = levels.get("scope_disagreements", 0)
    total = levels["level_disagreements"] + levels["judgement_disagreements"] + scope
    if total:
        share = 100 * levels["level_disagreements"] / total
        lines += [(f"- Pairwise disagreements (scores more than {DISAGREEMENT} apart): {total}. "
                   f"**{levels['level_disagreements']}** with different evidence levels ({share:.0f}%), "
                   f"**{scope}** with the same level but a different counted scope, "
                   f"**{levels['judgement_disagreements']}** with the same level and scope (judgement)."), ""]
    else:
        lines += [f"- No pairwise disagreements above {DISAGREEMENT}.", ""]
    lines += ["| Metric | " + " | ".join(EVIDENCE_LEVELS) + " |", "|---|" + "---|" * len(EVIDENCE_LEVELS)]
    for metric_id, counter in levels["counts"].items():
        lines.append(f"| {metric_id} | " + " | ".join(str(counter.get(lv, 0)) for lv in EVIDENCE_LEVELS) + " |")
    lines.append("")
    scoped = {m: c for m, c in levels.get("scopes", {}).items() if c}
    if scoped:
        lines += ["Scope counted by assessors with `observed` or `tested` evidence (Amendment 3):", "",
                  "| Metric | In scope (number of assessors) |", "|---|---|"]
        for metric_id, counter in scoped.items():
            cells = ", ".join(f"{n} {unit} ({k})" for (n, unit), k in sorted(counter.items()))
            lines.append(f"| {metric_id} | {cells} |")
        lines.append("")
    if levels["above_cap"]:
        lines += ["Scores above the cap for the recorded level (reported, not corrected):", ""]
        lines += [f"- {code} {metric}: score {score:.2f} with `{level}` (maximum {cap})"
                  for code, metric, score, level, cap in levels["above_cap"]]
    else:
        lines.append("No score exceeds the cap for its recorded evidence level.")
    return lines + [""]


def render_sensitivity(full: dict, reduced: dict, reviewer: str) -> list[str]:
    def top_state(part):
        if not part["states"]:
            return "n/a"
        state, count = part["states"].most_common(1)[0]
        return f"{state} ({count}/{len(part['participants'])})"

    return ["## Sensitivity: without the participant who reviewed the guide", "",
            f"Participant **{reviewer}** reviewed the scoring guide before the study (Amendment 1).", "",
            "| | All participants | Without " + reviewer + " |", "|---|---|---|",
            f"| ICC(2,1) | {fmt(full['icc'])} | {fmt(reduced['icc'])} |",
            f"| Fleiss' kappa (pass/fail) | {fmt(full['kappa'])} | {fmt(reduced['kappa'])} |",
            (f"| Kappa on evidence level | {fmt(full['evidence_levels']['kappa'])} | "
             f"{fmt(reduced['evidence_levels']['kappa'])} |"),
            f"| Most common run state | {top_state(full)} | {top_state(reduced)} |", ""]


def render(part1: dict, part2: dict, notes: list[str], sensitivity: list[str] | None = None) -> str:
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

    lines += [""] + render_evidence_levels(part1["evidence_levels"])
    lines += ["## Part 2: post-quantum inventory", ""]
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
    if sensitivity:
        lines += [""] + sensitivity
    return "\n".join(lines) + "\n"


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Analyse IACK validation study 1 submissions.")
    parser.add_argument("submissions", help="folder with one sub-folder per participant")
    parser.add_argument("--output", help="write the report to this file")
    parser.add_argument("--reviewer", help="participant code of the assessor who reviewed the guide; "
                        "adds the sensitivity analysis without them (Amendment 1)")
    args = parser.parse_args(argv)

    folder = Path(args.submissions)
    if not folder.is_dir():
        print(f"Not a folder: {folder}")
        return 1
    submissions, notes = load_submissions(folder)
    if len(submissions) < 2:
        print("At least 2 valid submissions are needed.")
        return 1
    part1 = analyse_part1(submissions)
    sensitivity = None
    if args.reviewer:
        if args.reviewer not in submissions:
            print(f"Reviewer code not found among valid submissions: {args.reviewer}")
            return 1
        others = {code: data for code, data in submissions.items() if code != args.reviewer}
        if len(others) >= 2:
            sensitivity = render_sensitivity(part1, analyse_part1(others), args.reviewer)
    report = render(part1, analyse_part2(submissions), notes, sensitivity)
    if args.output:
        Path(args.output).write_text(report, encoding="utf-8")
        print(f"Wrote: {args.output}")
    else:
        print(report)
    return 0


if __name__ == "__main__":
    sys.exit(main())
