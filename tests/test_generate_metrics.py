"""Tests for scripts/generate-metrics.py (loaded by path: the file name has a hyphen)."""

import importlib.util
import json
import time
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / "scripts" / "generate-metrics.py"
BUNDLED_INPUT = ROOT / "assets" / "data" / "assessment-input.json"


@pytest.fixture(scope="module")
def gm():
    spec = importlib.util.spec_from_file_location("generate_metrics", SCRIPT)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


@pytest.fixture()
def assessment():
    return json.loads(BUNDLED_INPUT.read_text(encoding="utf-8-sig"))


def pillar(payload, name):
    return next(p for p in payload["overview"]["pillars"] if p["name"] == name)


def test_payload_keeps_the_keys_the_powershell_pipeline_reads(gm, assessment):
    payload = gm.build_payload(assessment, input_name="assessment-input.json")

    assert payload["runId"].startswith("run-")
    for key in ("iackScore", "validationStatus", "confidence"):
        assert key in payload["overview"]
    for key in ("testsPassed", "testsFailed", "duration"):
        assert key in payload["validationLab"]
    json.dumps(payload)


def test_payload_declares_its_provenance(gm, assessment):
    meta = gm.build_payload(assessment, input_name="x.json")["meta"]
    assert meta == {"schemaVersion": 1, "dataKind": "assessment"}

    assessment["dataKind"] = "sample"
    assert gm.build_payload(assessment, input_name="x.json")["meta"]["dataKind"] == "sample"


def test_integrity_score_is_not_raised_when_the_manifest_exists(gm, assessment):
    payload = gm.build_payload(assessment, input_name="x.json", manifest_present=True)

    assert pillar(payload, "Integrity")["score"] == 78
    assert payload["integrity"]["score"] == 78
    assert payload["rawAssessment"]["metric_results"][0]["score"] == 0.78


def test_unmeasured_values_are_null_and_listed(gm, assessment):
    payload = gm.build_payload(assessment, input_name="x.json")

    assert payload["integrity"]["driftEvents"] is None
    assert payload["integrity"]["verifiedArtifacts"] is None
    assert payload["integrity"]["exceptions"] is None
    assert "integrity.driftEvents" in payload["notMeasured"]


def test_confidence_is_the_weakest_metric_confidence(gm, assessment):
    # The bundled input has a metric with only two evidence items (medium).
    assert gm.build_payload(assessment, input_name="x.json")["overview"]["confidence"] == "medium"

    assessment["metrics"][1]["evidence"].append("third item")
    assert gm.build_payload(assessment, input_name="x.json")["overview"]["confidence"] == "high"


def test_failed_metrics_are_reported_as_findings(gm, assessment):
    assessment["metrics"][3]["score"] = 0.2  # K1

    payload = gm.build_payload(assessment, input_name="x.json")

    assert payload["overview"]["openFindings"] == 1
    assert len(payload["overview"]["findings"]) == 1
    assert "K1" in payload["overview"]["findings"][0]
    assert payload["validationLab"]["testsFailed"] == 1
    assert payload["integrity"]["issues"] == []


def test_failed_integrity_metric_is_listed_under_integrity_issues(gm, assessment):
    assessment["metrics"][0]["score"] = 0.5  # I1

    payload = gm.build_payload(assessment, input_name="x.json")

    assert pillar(payload, "Integrity")["score"] == 50
    assert len(payload["integrity"]["issues"]) == 1
    assert "I1" in payload["integrity"]["issues"][0]


@pytest.mark.parametrize(
    ("previous", "expected"),
    [(80, "+2 pts"), (85, "-3 pts"), (82, "+0 pts"), (None, "n/a")],
)
def test_score_delta_is_computed_from_the_previous_run(gm, assessment, previous, expected):
    payload = gm.build_payload(assessment, input_name="x.json", previous_score=previous)

    assert payload["overview"]["iackScore"] == 82
    assert payload["overview"]["scoreDelta"] == expected


def test_duration_is_measured_not_hard_coded(gm, assessment):
    started = time.perf_counter() - 65

    assert gm.build_payload(assessment, input_name="x.json", started=started)["validationLab"][
        "duration"
    ] == "00:01:05"
    assert gm.build_payload(assessment, input_name="x.json")["validationLab"]["duration"] == (
        "00:00:00"
    )


def test_log_lines_only_describe_steps_that_happened(gm, assessment):
    lines = gm.build_payload(assessment, input_name="x.json")["validationLab"]["logLines"]

    assert not any("written" in line or "Export completed" in line for line in lines)
    assert any("Loaded assessment input: x.json" in line for line in lines)


def test_lowercase_domains_give_the_same_pillar_scores(gm, assessment):
    for metric in assessment["metrics"]:
        metric["domain"] = metric["domain"].lower().replace(" ", "_")

    payload = gm.build_payload(assessment, input_name="x.json")

    scores = {p["name"]: p["score"] for p in payload["overview"]["pillars"]}
    assert scores == {
        "Integrity": 78,
        "Authenticity": 84,
        "Confidentiality": 81,
        "Key Management": 85,
    }


def test_a_missing_pillar_is_not_measured_instead_of_zero(gm, assessment):
    assessment["metrics"] = assessment["metrics"][:3]
    for metric in assessment["metrics"]:
        metric["weight"] = round(1 / 3, 6)
    assessment["metrics"][2]["weight"] = 1 - 2 * round(1 / 3, 6)

    payload = gm.build_payload(assessment, input_name="x.json")

    assert pillar(payload, "Key Management") == {
        "name": "Key Management",
        "score": None,
        "status": "not-measured",
    }


def test_invalid_input_is_rejected(gm, assessment):
    assessment["metrics"][0]["weight"] = 0.5

    with pytest.raises(ValueError, match="weights must sum"):
        gm.build_payload(assessment, input_name="x.json")


def test_load_input_rejects_non_object_json(gm, tmp_path):
    path = tmp_path / "list.json"
    path.write_text("[]", encoding="utf-8")

    with pytest.raises(TypeError):
        gm.load_input(path)


def test_artifact_manifest_detection(gm, tmp_path):
    manifest = tmp_path / "hashes.txt"

    assert gm.artifact_manifest_present(manifest) is False
    manifest.write_text("", encoding="utf-8")
    assert gm.artifact_manifest_present(manifest) is False
    manifest.write_text("abc  file\n", encoding="utf-8")
    assert gm.artifact_manifest_present(manifest) is True


def test_read_previous_score(gm, tmp_path):
    current = tmp_path / "current-metrics.json"

    assert gm.read_previous_score(current) is None
    current.write_text("not json", encoding="utf-8")
    assert gm.read_previous_score(current) is None
    current.write_text("﻿" + json.dumps({"overview": {"iackScore": 82}}), encoding="utf-8")
    assert gm.read_previous_score(current) == 82


def test_pillar_score_uses_every_metric_in_the_pillar(gm, assessment):
    # Two integrity metrics: the pillar must average them, not keep the last one.
    assessment["metrics"].append(
        {
            "metric_id": "I-2",
            "metric_name": "Second integrity control",
            "domain": "integrity",
            "weight": 0.0,
            "threshold": 0.7,
            "confidence_rule": "evidence_count",
            "score": 0.2,
            "evidence": ["e1"],
        }
    )
    payload = gm.build_payload(assessment, input_name="x.json")
    integrity = next(p for p in payload["overview"]["pillars"] if p["name"] == "Integrity")
    first = next(m for m in assessment["metrics"] if m["domain"].lower() == "integrity")
    assert integrity["score"] == round(first["score"] * 100)
