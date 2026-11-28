"""Export IACK assessment metrics as a dashboard-ready JSON payload.

Every value in the payload is either computed from the assessment input or
exported as ``null`` and listed under ``notMeasured``. Nothing is hard-coded to
look like a measurement.
"""

from __future__ import annotations

import json
import sys
import time
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / "src"
DEFAULT_INPUT = ROOT / "assets" / "data" / "assessment-input.json"
DEFAULT_OUTPUT = ROOT / "outputs" / "metrics-output.json"
PREVIOUS_METRICS = ROOT / "assets" / "data" / "current-metrics.json"
ARTIFACT_MANIFEST = ROOT / "assets" / "data" / "iack-artifact-hashes.txt"

if str(SRC) not in sys.path:
    sys.path.insert(0, str(SRC))

from iack.domains import DISPLAY_NAMES, PILLARS, normalize_domain
from iack.metrics.model import score_assessment
from iack.validators.assessment_validator import validate_assessment

CONFIDENCE_RANK = {"low": 0, "medium": 1, "high": 2}
NOT_MEASURED = [
    "integrity.driftEvents",
    "integrity.verifiedArtifacts",
    "integrity.exceptions",
]


def load_input(path: Path) -> dict:
    if not path.exists():
        raise FileNotFoundError(f"Assessment input file not found: {path}")

    with path.open("r", encoding="utf-8-sig") as f:
        data = json.load(f)

    if not isinstance(data, dict):
        raise TypeError("Assessment input must be a JSON object.")
    return data


def read_previous_score(path: Path = PREVIOUS_METRICS) -> int | None:
    """Score of the previous run, or None when there is no readable previous run."""
    try:
        with path.open("r", encoding="utf-8-sig") as f:
            return int(json.load(f)["overview"]["iackScore"])
    except (OSError, ValueError, KeyError, TypeError):
        return None


def artifact_manifest_present(path: Path = ARTIFACT_MANIFEST) -> bool:
    """True when a non-empty hash manifest exists. It is not verified here."""
    return path.exists() and path.stat().st_size > 0


def build_data_kind(assessment: dict) -> str:
    """Provenance label for consumers: "sample" if the input says so, else "assessment"."""
    declared = assessment.get("dataKind")
    return declared if isinstance(declared, str) and declared.strip() else "assessment"


def build_status(score: int, failed: int) -> str:
    if failed == 0:
        return "Passed"
    if failed <= 2 and score >= 70:
        return "Review"
    return "Action Required"


def weakest_confidence(metric_results: list[dict]) -> str:
    """Overall confidence is the lowest confidence of any metric (weakest link)."""
    levels = [m["confidence"] for m in metric_results if m.get("confidence") in CONFIDENCE_RANK]
    return min(levels, key=CONFIDENCE_RANK.__getitem__) if levels else "low"


def build_next_action(manifest_present: bool, failed: int) -> str:
    if failed == 0 and manifest_present:
        return (
            "Artifact hash manifest is present; verify it independently of the "
            "pipeline that generates it."
        )
    if failed == 0:
        return "Assessment passed; refine live data ingestion and strengthen artifact traceability."
    if manifest_present:
        return (
            "Review failed controls, check the artifact hash manifest independently, "
            "and rerun validation."
        )
    return "Review failed controls, improve evidence mapping, and rerun validation."


def build_changes(manifest_present: bool) -> list[str]:
    changes = [
        "Loaded assessment input from JSON and validated it against the shared schema.",
        "Generated normalized cockpit export from the framework scoring model.",
        "Mapped Overview, Validation Lab, Integrity, and Reports for dashboard consumption.",
    ]
    if manifest_present:
        changes.append("Artifact hash manifest detected (informational; not used in scoring).")
    else:
        changes.append("Artifact hash manifest not detected.")
    return changes


def pillar_status(score: int | None) -> str:
    if score is None:
        return "not-measured"
    if score >= 85:
        return "good"
    if score >= 70:
        return "watch"
    return "action"


def format_duration(seconds: float) -> str:
    total = round(seconds)
    hours, rest = divmod(total, 3600)
    minutes, secs = divmod(rest, 60)
    return f"{hours:02d}:{minutes:02d}:{secs:02d}"


def format_score_delta(score: int, previous_score: int | None) -> str:
    if previous_score is None:
        return "n/a"
    return f"{score - previous_score:+d} pts"


def describe_failure(metric: dict) -> str:
    return (
        f"{metric['metric_id']} {metric['metric_name']}: "
        f"score {metric['score']} is below threshold {metric['threshold']}"
    )


def build_payload(
    assessment: dict,
    *,
    input_name: str,
    previous_score: int | None = None,
    manifest_present: bool = False,
    started: float | None = None,
    now: datetime | None = None,
) -> dict:
    """Validate and score an assessment and return the dashboard payload.

    ``started`` is a ``time.perf_counter()`` reading taken when the run began;
    the reported duration is the time elapsed since then.
    """
    errors = validate_assessment(assessment)
    if errors:
        raise ValueError("Invalid assessment input:\n- " + "\n- ".join(errors))

    result = score_assessment(assessment)
    metrics = result["metric_results"]

    pillar_scores = {
        normalize_domain(item["domain"]): round(item["score"] * 100) for item in metrics
    }
    overall_score = round(result["overall_weighted_score"] * 100)
    passed = result["metrics_passed"]
    failed = result["metrics_failed"]

    run_timestamp = now or datetime.now().astimezone()
    run_id = f"run-{run_timestamp.strftime('%Y-%m-%d-%H%M%S')}"
    elapsed = 0.0 if started is None else time.perf_counter() - started

    failed_metrics = [m for m in metrics if not m["passed"]]
    findings = [describe_failure(m) for m in failed_metrics]
    integrity_issues = [
        describe_failure(m) for m in failed_metrics if normalize_domain(m["domain"]) == "integrity"
    ]

    pillars = []
    for key in PILLARS:
        score = pillar_scores.get(key)
        pillars.append(
            {"name": DISPLAY_NAMES[key], "score": score, "status": pillar_status(score)}
        )

    return {
        "meta": {"schemaVersion": 1, "dataKind": build_data_kind(assessment)},
        "runId": run_id,
        "overview": {
            "iackScore": overall_score,
            "validationStatus": build_status(overall_score, failed),
            "confidence": weakest_confidence(metrics),
            "openFindings": failed,
            "findings": findings,
            "lastRun": run_timestamp.strftime("%Y-%m-%d %H:%M:%S"),
            "scoreDelta": format_score_delta(overall_score, previous_score),
            "nextAction": build_next_action(manifest_present, failed),
            "changes": build_changes(manifest_present),
            "pillars": pillars,
        },
        "validationLab": {
            "activeDataset": result["assessment_id"],
            "scenario": result["system_name"],
            "runId": run_id,
            "unit": "metric threshold checks",
            "testsPassed": passed,
            "testsFailed": failed,
            "duration": format_duration(elapsed),
            "logLines": [
                "[INFO] IACK metrics exporter started",
                f"[INFO] Loaded assessment input: {input_name}",
                "[PASS] Input validation passed",
                f"[PASS] score_assessment completed ({len(metrics)} metrics)",
            ],
        },
        "integrity": {
            "score": pillar_scores.get("integrity"),
            "driftEvents": None,
            "verifiedArtifacts": None,
            "exceptions": None,
            "summary": (
                "Integrity score comes from the assessment input. Drift events, verified "
                "artifacts and exceptions are not measured by this exporter."
            ),
            "issues": integrity_issues,
        },
        "reports": {
            "executiveSummary": (
                "The IACK Cockpit MVP generated a validation-first security metrics "
                "snapshot for operational review."
            ),
            "technicalSummary": (
                "Metrics were computed through score_assessment and serialized into a "
                "dashboard-ready JSON artifact."
            ),
            "researchSummary": (
                "This export links structured assessment input to cockpit reporting, "
                "validation evidence, and downstream analysis."
            ),
            "exports": [
                "Cockpit JSON artifact",
                "Validation history snapshot",
                "Formula changelog linkage",
            ],
        },
        "notMeasured": list(NOT_MEASURED),
        "rawAssessment": result,
    }


def main() -> int:
    started = time.perf_counter()
    input_path = Path(sys.argv[1]).resolve() if len(sys.argv) > 1 else DEFAULT_INPUT

    try:
        assessment = load_input(input_path)
        payload = build_payload(
            assessment,
            input_name=input_path.name,
            previous_score=read_previous_score(),
            manifest_present=artifact_manifest_present(),
            started=started,
        )
    except (FileNotFoundError, TypeError, ValueError) as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 1

    DEFAULT_OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    with DEFAULT_OUTPUT.open("w", encoding="utf-8") as f:
        json.dump(payload, f, indent=2)

    print(f"Wrote {DEFAULT_OUTPUT}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
