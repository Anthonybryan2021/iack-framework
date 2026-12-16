# Copyright 2026 Félix Antonio Cepeda
# SPDX-License-Identifier: Apache-2.0

"""Check a validation study submission before sending it (participants run this).

Usage:
    python validation-study/analysis/check_submission.py assessment.json pqc-inventory.json

It runs the IACK checks and the study-specific checks: evidence levels, coverage, score caps,
fixed values and system names. It changes nothing; it only reports.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

from iack.metrics.pqc import compute_pqc_metrics
from iack.validators.assessment_validator import validate_assessment

SYSTEMS = (
    "patient-portal", "internal-api", "ehr-db", "backup", "vpn-bastion",
    "imaging-pacs", "build-signing", "hr-app", "file-shares",
)
LEVEL_CAPS = {"declarative": 0.25, "documented": 0.5, "observed": 0.75, "tested": 1.0}
COVERAGE_LEVELS = ("observed", "tested")
# Amendment 4: the unit each metric's coverage is counted in (METRICS.md).
COVERAGE_UNITS = {
    "I-1": "systems", "I-2": "systems", "A-1": "accounts", "A-2": "service connections",
    "C-1": "systems", "C-2": "systems", "K-1": "keys and certificates", "K-2": "keys",
}
FIXED_WEIGHT, FIXED_THRESHOLD = 0.125, 0.7
FIXED_SYSTEMS_TOTAL, FIXED_YEARS_TO_CRQC = 9, 15


def check_assessment(assessment: dict) -> tuple[list[str], list[str]]:
    """Return (errors, warnings). Errors must be fixed; warnings deserve a second look."""
    errors = list(validate_assessment(assessment))
    warnings = []
    for metric in assessment.get("metrics", []):
        metric_id = metric.get("metric_id", "?")
        level = metric.get("evidence_level")
        if level not in LEVEL_CAPS:
            errors.append(f"{metric_id} evidence_level must be one of {', '.join(LEVEL_CAPS)} (got {level!r})")
        elif isinstance(metric.get("score"), (int, float)) and metric["score"] > LEVEL_CAPS[level]:
            warnings.append(
                f"{metric_id} score {metric['score']} is above the maximum {LEVEL_CAPS[level]} for "
                f"'{level}' evidence (see Evidence levels in METRICS.md)"
            )
        errors.extend(check_coverage(metric_id, level, metric.get("coverage")))
        if metric.get("weight") != FIXED_WEIGHT or metric.get("threshold") != FIXED_THRESHOLD:
            errors.append(f"{metric_id} weight and threshold must stay at {FIXED_WEIGHT} and {FIXED_THRESHOLD}")
    return errors, warnings


def check_coverage(metric_id: str, level: object, coverage: object) -> list[str]:
    """Amendment 3: observed and tested evidence must state its scope."""
    if level not in COVERAGE_LEVELS:
        return []
    example = '{"covered": 7, "in_scope": 10, "unit": "servers"}'
    if not isinstance(coverage, dict):
        return [f"{metric_id} coverage is required for '{level}' evidence, for example {example}"]
    covered, in_scope, unit = coverage.get("covered"), coverage.get("in_scope"), coverage.get("unit")
    if not all(isinstance(v, int) and not isinstance(v, bool) for v in (covered, in_scope)):
        return [f"{metric_id} coverage covered and in_scope must be whole numbers, for example {example}"]
    errors = []
    if in_scope < 1 or not 0 <= covered <= in_scope:
        errors.append(f"{metric_id} coverage must satisfy 0 <= covered <= in_scope and in_scope >= 1")
    expected = COVERAGE_UNITS.get(metric_id)
    if not isinstance(unit, str) or not unit.strip():
        errors.append(f"{metric_id} coverage unit must name what you counted, such as \"servers\" or \"accounts\"")
    elif expected and unit.strip().lower() != expected:
        errors.append(f"{metric_id} coverage unit must be \"{expected}\" (see the metrics table in METRICS.md), not \"{unit}\"")
    return errors


def check_inventory(inventory: dict) -> list[str]:
    errors = []
    if inventory.get("systems_total") != FIXED_SYSTEMS_TOTAL:
        errors.append(f"systems_total must stay at {FIXED_SYSTEMS_TOTAL}")
    if (inventory.get("assumptions") or {}).get("years_to_crqc") != FIXED_YEARS_TO_CRQC:
        errors.append(f"assumptions.years_to_crqc must stay at {FIXED_YEARS_TO_CRQC}")
    for asset in inventory.get("assets", []):
        if asset.get("system") not in SYSTEMS:
            errors.append(
                f"{asset.get('asset_id', '?')} system {asset.get('system')!r} is not one of the 9 systems in "
                "ORGANIZATION.md. Assign the asset to the system it serves."
            )
    try:
        compute_pqc_metrics(inventory, weight=0.1)
    except ValueError as exc:
        errors.extend(str(exc).split("; "))
    return errors


def main(argv: list[str] | None = None) -> int:
    args = sys.argv[1:] if argv is None else argv
    if len(args) != 2:
        print("Usage: check_submission.py assessment.json pqc-inventory.json")
        return 2
    assessment = json.loads(Path(args[0]).read_text(encoding="utf-8-sig"))
    inventory = json.loads(Path(args[1]).read_text(encoding="utf-8-sig"))

    errors, warnings = check_assessment(assessment)
    errors += check_inventory(inventory)
    for error in errors:
        print(f"ERROR: {error}")
    for warning in warnings:
        print(f"WARNING: {warning}")
    if errors:
        print("Fix the errors above before submitting.")
        return 1
    print("Submission looks complete." + (" Review the warnings above." if warnings else ""))
    return 0


if __name__ == "__main__":
    sys.exit(main())
