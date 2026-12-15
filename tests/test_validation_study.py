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
    assert analyze.label_kappa(-0.1) == "poor, below chance"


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


def mock_participant(scores, shelf_shift=0, levels=None, in_scope=9):
    assessment = json.loads((STUDY / "templates" / "assessment.json").read_text(encoding="utf-8"))
    levels = levels or ["tested"] * len(scores)
    for metric, score, level in zip(assessment["metrics"], scores, levels):
        metric["score"] = score
        metric["evidence"] = ["E-01", "E-02"] if metric["metric_id"] == "I-1" else ["E-09"]
        metric["evidence_level"] = level
        if level in ("observed", "tested"):
            metric["coverage"] = {"covered": min(5, in_scope), "in_scope": in_scope,
                                  "unit": check.COVERAGE_UNITS[metric["metric_id"]]}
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


# ------------------------------------------------ Amendment 1: evidence levels

def test_guide_lists_the_evidence_levels_and_caps_used_by_the_analysis():
    guide = (STUDY / "scenario" / "METRICS.md").read_text(encoding="utf-8")
    for level, cap in analyze.LEVEL_CAPS.items():
        assert re.search(rf"\| `{level}` \|.*\*\*{cap}\*\* \|", guide), level
    template = json.loads((STUDY / "templates" / "assessment.json").read_text(encoding="utf-8"))
    assert all(m["evidence_level"] is None for m in template["metrics"])
    assert all(m["coverage"] is None for m in template["metrics"])
    for rule in ("named owner", "full cycle", "Contradiction", "`coverage` field"):
        assert rule in guide, rule


def test_scores_above_the_level_cap_are_reported():
    base = [0.4, 0.5, 0.6, 0.3, 0.6, 0.5, 0.4, 0.3]
    levels = ["declarative"] + ["tested"] * 7  # I-1 scored 0.4 with only declarative evidence
    part1 = analyze.analyse_part1(
        {"P01": {"assessment": mock_participant(base, levels=levels)[0], "inventory": None},
         "P02": {"assessment": mock_participant(base)[0], "inventory": None}}
    )
    assert part1["evidence_levels"]["above_cap"] == [("P01", "I-1", 0.4, "declarative", 0.25)]


def test_disagreements_are_split_into_evidence_level_and_judgement():
    base = [0.4, 0.5, 0.6, 0.3, 0.6, 0.5, 0.4, 0.3]
    higher = [round(x + 0.3, 2) for x in base]
    # P02 differs from P01 by 0.3 everywhere. On I-1 they recorded different levels.
    levels_p01 = ["documented"] + ["tested"] * 7
    part1 = analyze.analyse_part1(
        {"P01": {"assessment": mock_participant(base, levels=levels_p01)[0], "inventory": None},
         "P02": {"assessment": mock_participant(higher)[0], "inventory": None}}
    )
    levels = part1["evidence_levels"]
    assert levels["level_disagreements"] == 1
    assert levels["judgement_disagreements"] == 7
    assert levels["scope_disagreements"] == 0


def test_same_level_disagreements_with_a_different_scope_are_counted_apart():
    base = [0.4, 0.5, 0.6, 0.3, 0.6, 0.5, 0.4, 0.3]
    higher = [round(x + 0.3, 2) for x in base]
    # Same level everywhere; P02 counted 6 systems in scope instead of 9.
    part1 = analyze.analyse_part1(
        {"P01": {"assessment": mock_participant(base)[0], "inventory": None},
         "P02": {"assessment": mock_participant(higher, in_scope=6)[0], "inventory": None}}
    )
    levels = part1["evidence_levels"]
    assert levels["scope_disagreements"] == 8
    assert levels["judgement_disagreements"] == 0
    assert levels["scopes"]["I-1"] == {(9, "systems"): 1, (6, "systems"): 1}
    report = "\n".join(analyze.render_evidence_levels(levels))
    assert "| I-1 | 6 systems (1), 9 systems (1) |" in report


def test_missing_level_is_left_out_of_level_measures_only():
    base = [0.4, 0.5, 0.6, 0.3, 0.6, 0.5, 0.4, 0.3]
    assessment = mock_participant(base)[0]
    assessment["metrics"][0]["evidence_level"] = "very good"
    part1 = analyze.analyse_part1(
        {"P01": {"assessment": assessment, "inventory": None},
         "P02": {"assessment": mock_participant(base)[0], "inventory": None}}
    )
    assert part1["evidence_levels"]["missing"] == 1
    assert part1["evidence_levels"]["kappa_metrics"] == 7
    assert part1["per_metric"]["I-1"]["n"] == 2


def test_report_includes_levels_and_reviewer_sensitivity(tmp_path):
    base = [0.4, 0.5, 0.6, 0.3, 0.6, 0.5, 0.4, 0.3]
    participants = {}
    for n, shift in enumerate([0.0, 0.05, -0.05, 0.1, 0.3]):
        scores = [min(1.0, max(0.0, round(x + shift, 2))) for x in base]
        level = "observed" if n == 4 else "tested"
        participants[f"P{n + 1:02d}"] = mock_participant(scores, shelf_shift=n, levels=[level] * 8)
    write_submissions(tmp_path, participants)

    output = tmp_path / "report.md"
    assert analyze.main([str(tmp_path), "--reviewer", "P05", "--output", str(output)]) == 0
    report = output.read_text(encoding="utf-8")
    assert "### Evidence levels (Amendment 1)" in report
    assert "Kappa on evidence level" in report
    assert "Participant **P05** reviewed the scoring guide" in report
    assert "P05 I-2: score 0.80 with `observed` (maximum 0.75)" in report


def test_unknown_reviewer_code_is_an_error(tmp_path):
    base = [0.4, 0.5, 0.6, 0.3, 0.6, 0.5, 0.4, 0.3]
    write_submissions(tmp_path, {"P01": mock_participant(base), "P02": mock_participant(base)})
    assert analyze.main([str(tmp_path), "--reviewer", "P09"]) == 1


# ------------------------------------------------ participant check script (Amendment 2)

spec_check = importlib.util.spec_from_file_location("check_submission", STUDY / "analysis" / "check_submission.py")
check = importlib.util.module_from_spec(spec_check)
spec_check.loader.exec_module(check)


def test_check_script_accepts_a_complete_submission():
    assessment, inventory = mock_participant([0.4, 0.5, 0.6, 0.3, 0.6, 0.5, 0.4, 0.3])
    inventory["systems_total"] = 9
    errors, warnings = check.check_assessment(assessment)
    assert errors == [] and warnings == []
    assert check.check_inventory(inventory) == []


def test_check_script_reports_missing_level_cap_and_fixed_values():
    assessment, _ = mock_participant([0.9, 0.5, 0.6, 0.3, 0.6, 0.5, 0.4, 0.3],
                                     levels=["observed", None] + ["tested"] * 6)
    assessment["metrics"][2]["weight"] = 0.2
    errors, warnings = check.check_assessment(assessment)
    assert any("I-2 evidence_level" in e for e in errors)
    assert any("A-1 weight and threshold" in e for e in errors)
    assert warnings == [("I-1 score 0.9 is above the maximum 0.75 for 'observed' evidence "
                         "(see Evidence levels in METRICS.md)")]


def test_check_script_requires_coverage_for_observed_and_tested():
    assessment, _ = mock_participant([0.4, 0.5, 0.6, 0.3, 0.6, 0.5, 0.4, 0.3],
                                     levels=["documented", "observed"] + ["tested"] * 6)
    assert assessment["metrics"][0]["coverage"] is None  # not needed for documented
    assessment["metrics"][1]["coverage"] = None
    assessment["metrics"][2]["coverage"] = {"covered": 12, "in_scope": 10, "unit": "accounts"}  # A-1
    assessment["metrics"][3]["coverage"] = {"covered": 3, "in_scope": 9, "unit": ""}
    assessment["metrics"][4]["coverage"] = {"covered": "all", "in_scope": 9, "unit": "systems"}
    errors, _ = check.check_assessment(assessment)
    assert any(e.startswith("I-2 coverage is required for 'observed'") for e in errors)
    assert any(e.startswith("A-1 coverage must satisfy") for e in errors)
    assert any(e.startswith("A-2 coverage unit") for e in errors)
    assert any(e.startswith("C-1 coverage covered and in_scope must be whole numbers") for e in errors)
    assert not any(e.startswith("I-1 coverage") for e in errors)


def test_check_script_rejects_system_names_outside_scope():
    _, inventory = mock_participant([0.4] * 8)
    inventory["assets"][0]["system"] = "internal-ca"
    errors = check.check_inventory(inventory)
    assert any("'internal-ca' is not one of the 9 systems" in e for e in errors)


def test_check_script_cli(tmp_path, capsys):
    assessment, inventory = mock_participant([0.4] * 8)
    (tmp_path / "a.json").write_text(json.dumps(assessment), encoding="utf-8")
    (tmp_path / "i.json").write_text(json.dumps(inventory), encoding="utf-8")
    assert check.main([str(tmp_path / "a.json"), str(tmp_path / "i.json")]) == 0
    assert "Submission looks complete." in capsys.readouterr().out


def test_check_script_requires_the_coverage_unit_from_metrics_md():
    assessment, _ = mock_participant([0.4, 0.5, 0.6, 0.3, 0.6, 0.5, 0.4, 0.3])
    assessment["metrics"][1]["coverage"] = {"covered": 15, "in_scope": 18, "unit": "changes"}  # I-2
    assessment["metrics"][6]["coverage"] = {"covered": 2, "in_scope": 6, "unit": "Keys and certificates"}  # K-1
    errors, _ = check.check_assessment(assessment)
    assert any(e.startswith('I-2 coverage unit must be "systems"') for e in errors)
    assert not any(e.startswith("K-1 coverage") for e in errors)  # case does not matter
    guide = (STUDY / "scenario" / "METRICS.md").read_text(encoding="utf-8")
    for metric_id, unit in check.COVERAGE_UNITS.items():
        assert f"| **{metric_id}** |" in guide and f" {unit} |" in guide


def test_algorithm_table_matches_iack_pqc():
    from iack.metrics.pqc import classify_algorithm

    table = (STUDY / "scenario" / "ALGORITHMS.md").read_text(encoding="utf-8")
    rows = re.findall(r"^\| `([^`]+)` \| [^|]+ \| `([a-z_]+)` \|$", table, flags=re.MULTILINE)
    assert len(rows) >= 15
    for name, category in rows:
        assert classify_algorithm(name) == category, name
    # The table tells participants not to record a bare curve name; keep that true.
    assert classify_algorithm("prime256v1") is None
