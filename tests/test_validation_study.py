import copy
import importlib.util
import json
import re
from pathlib import Path

import pytest

from iack.metrics.pqc import compute_pqc_metrics
from iack.validators.assessment_validator import validate_assessment

STUDY = Path(__file__).resolve().parents[1] / "validation-study"
spec = importlib.util.spec_from_file_location("analyze", STUDY / "analysis" / "analyze.py")
analyze = importlib.util.module_from_spec(spec)
spec.loader.exec_module(analyze)


# ------------------------------------------------ statistics vs published examples

def test_icc_matches_shrout_and_fleiss_1979():
    # Table 2 of Shrout & Fleiss (1979): 6 targets x 4 judges; ICC(2,1) = 0.29.
    ratings = [[9, 2, 5, 8], [6, 1, 3, 2], [8, 4, 6, 8], [7, 1, 2, 6], [10, 5, 6, 9], [6, 2, 4, 7]]
    assert analyze.icc_2_1(ratings) == pytest.approx(0.29, abs=0.005)


def test_icc_is_one_for_identical_raters():
    ratings = [[0.2, 0.2, 0.2], [0.5, 0.5, 0.5], [0.9, 0.9, 0.9]]
    assert analyze.icc_2_1(ratings) == pytest.approx(1.0)


def test_icc_is_undefined_for_too_little_data():
    assert analyze.icc_2_1([[0.5, 0.6]]) is None


def test_fleiss_kappa_matches_fleiss_1971_example():
    # Worked example (10 subjects, 14 raters, 5 categories); kappa = 0.210.
    counts = [
        [0, 0, 0, 0, 14], [0, 2, 6, 4, 2], [0, 0, 3, 5, 6], [0, 3, 9, 2, 0], [2, 2, 8, 1, 1],
        [7, 7, 0, 0, 0], [3, 2, 6, 3, 0], [2, 5, 3, 2, 2], [6, 5, 2, 1, 0], [0, 2, 2, 3, 7],
    ]
    assert analyze.fleiss_kappa(counts) == pytest.approx(0.210, abs=0.001)


def test_fleiss_kappa_is_undefined_when_everyone_picks_one_category():
    assert analyze.fleiss_kappa([[5, 0], [5, 0]]) is None


def test_interpretation_labels():
    assert analyze.label_icc(0.49) == "poor"
    assert analyze.label_icc(0.8) == "good"
    assert analyze.label_kappa(0.35) == "fair"
    assert analyze.label_kappa(None) == "undefined"
    assert analyze.label_kappa(-0.1) == "poor (below chance)"


# ------------------------------------------------ package consistency

def test_every_evidence_file_exists_and_is_numbered():
    files = sorted(p.name for p in (STUDY / "scenario" / "evidence").glob("E-*.md"))
    assert [f[:4] for f in files] == [f"E-{i:02d}" for i in range(1, 15)]


def test_metrics_guide_and_template_list_the_same_metrics():
    guide = (STUDY / "scenario" / "METRICS.md").read_text(encoding="utf-8")
    guide_ids = re.findall(r"\| \*\*([IACK]-[12])\*\* \|", guide)
    template = json.loads((STUDY / "templates" / "assessment.json").read_text(encoding="utf-8"))
    assert guide_ids == [m["metric_id"] for m in template["metrics"]]
    assert sum(m["weight"] for m in template["metrics"]) == pytest.approx(1.0)


def test_templates_fail_validation_until_filled_in():
    template = json.loads((STUDY / "templates" / "assessment.json").read_text(encoding="utf-8"))
    assert validate_assessment(template)
    inventory = json.loads((STUDY / "templates" / "pqc-inventory.json").read_text(encoding="utf-8"))
    with pytest.raises(ValueError):
        compute_pqc_metrics(inventory, weight=0.1)


# ------------------------------------------------ end to end with mock participants

MOCK_INVENTORY_ASSETS = [
    ("patient-portal", "X25519", "key_establishment", 1, 1),
    ("patient-portal", "ECDSA", "signature", None, None),
    ("internal-api", "X25519MLKEM768", "key_establishment", 25, 0),
    ("internal-api", "RSA-PSS", "signature", None, None),
    ("vpn-bastion", "sntrup761x25519-sha512", "key_establishment", 1, 0),
    ("vpn-bastion", "ssh-ed25519", "signature", None, None),
    ("backup", "curve25519-sha256", "key_establishment", 25, 2),
    ("backup", "RSA_4096", "encryption", 25, 2),
    ("imaging-pacs", "ECDHE-RSA-AES128-GCM-SHA256", "key_establishment", 15, 4),
    ("build-signing", "Ed25519", "signature", None, None),
    ("ehr-db", "AES-256-GCM", "encryption", 25, 0),
]


def mock_participant(scores, shelf_shift=0):
    assessment = json.loads((STUDY / "templates" / "assessment.json").read_text(encoding="utf-8"))
    for metric, score in zip(assessment["metrics"], scores):
        metric["score"] = score
        metric["evidence"] = ["E-01", "E-02"] if metric["metric_id"] == "I-1" else ["E-09"]
    inventory = json.loads((STUDY / "templates" / "pqc-inventory.json").read_text(encoding="utf-8"))
    inventory["assets"] = []
    for i, (system, algorithm, use, shelf, migration) in enumerate(MOCK_INVENTORY_ASSETS, start=1):
        asset = {"asset_id": f"A-{i:02d}", "system": system, "algorithm": algorithm, "use": use,
                 "evidence": ["E-13"]}
        if shelf is not None:
            asset["data_shelf_life_years"] = shelf + shelf_shift
            asset["migration_time_years"] = migration
        inventory["assets"].append(asset)
    return assessment, inventory


def write_submissions(tmp_path, participants):
    for code, (assessment, inventory) in participants.items():
        folder = tmp_path / code
        folder.mkdir()
        (folder / "assessment.json").write_text(json.dumps(assessment), encoding="utf-8")
        (folder / "pqc-inventory.json").write_text(json.dumps(inventory), encoding="utf-8")


def test_mock_participant_passes_iack_checks():
    assessment, inventory = mock_participant([0.4, 0.5, 0.6, 0.3, 0.6, 0.5, 0.4, 0.3])
    assert validate_assessment(assessment) == []
    metrics = {m["metric_id"]: m for m in compute_pqc_metrics(inventory, weight=0.1)}
    assert metrics["KM-PQC-01"]["score"] == round(7 / 9, 4)
    # backup key exchange and backup key wrap (25 + 2 > 15) and PACS (15 + 4 > 15) are exposed
    assert sorted(metrics["KM-PQC-02"]["details"]["exposed_assets"]) == ["A-07", "A-08", "A-09"]


def test_end_to_end_report(tmp_path):
    base = [0.4, 0.5, 0.6, 0.3, 0.6, 0.5, 0.4, 0.3]
    participants = {}
    for n, shift in enumerate([0.0, 0.05, -0.05, 0.1, 0.35]):
        scores = [min(1.0, max(0.0, round(s + shift, 2))) for s in base]
        participants[f"P{n + 1:02d}"] = mock_participant(scores, shelf_shift=n)
    broken = copy.deepcopy(participants["P01"])
    broken[0]["metrics"][0]["score"] = None
    participants["P99"] = broken
    write_submissions(tmp_path, participants)

    output = tmp_path / "report.md"
    assert analyze.main([str(tmp_path), "--output", str(output)]) == 0
    report = output.read_text(encoding="utf-8")
    assert "Complete submissions: **5**" in report
    assert "P99: excluded" in report
    assert "ICC(2,1):" in report and "Fleiss' kappa" in report
    assert "| I-1 | integrity |" in report
    assert "KM-PQC-02" in report
    assert "needs clearer guidance" in report  # P05 shifts every score by +0.35
