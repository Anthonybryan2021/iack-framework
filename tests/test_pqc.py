import copy
import json
import re
from pathlib import Path

import pytest

from iack.metrics.model import score_assessment
from iack.metrics.pqc import (
    CATEGORY_HYBRID,
    CATEGORY_PQC,
    CATEGORY_SYMMETRIC,
    CATEGORY_VULNERABLE,
    PQC_TOKENS,
    SYMMETRIC_TOKENS,
    VULNERABLE_TOKENS,
    classify_algorithm,
    compute_pqc_metrics,
    main,
    validate_inventory,
)
from iack.validators.assessment_validator import validate_assessment

EXAMPLE = Path(__file__).resolve().parents[1] / "examples" / "pqc-inventory.json"


def load_example():
    return json.loads(EXAMPLE.read_text(encoding="utf-8"))


def test_documented_algorithm_tokens_and_examples():
    doc = EXAMPLE.parents[1] / "docs" / "algorithm-classification.md"
    expected = {
        CATEGORY_PQC: set(PQC_TOKENS),
        CATEGORY_VULNERABLE: set(VULNERABLE_TOKENS),
        CATEGORY_SYMMETRIC: set(SYMMETRIC_TOKENS),
        CATEGORY_HYBRID: set(),
    }
    documented = {}
    for line in doc.read_text(encoding="utf-8").splitlines():
        if not line.startswith("|"):
            continue
        category, tokens, examples = (cell.strip() for cell in line.strip("|").split("|"))
        if category not in expected:
            continue
        assert category not in documented
        documented[category] = set(re.findall(r"`([^`]+)`", tokens))
        names = re.findall(r"`([^`]+)`", examples)
        assert names
        for name in names:
            assert classify_algorithm(name) == category, name
    assert documented == expected


@pytest.mark.parametrize(
    ("name", "expected"),
    [
        ("RSA-2048", CATEGORY_VULNERABLE),
        ("RSA-OAEP-3072", CATEGORY_VULNERABLE),
        ("ECDHE-X25519", CATEGORY_VULNERABLE),
        ("ECDSA P-256", CATEGORY_VULNERABLE),
        ("Ed25519", CATEGORY_VULNERABLE),
        ("secp384r1", CATEGORY_VULNERABLE),
        ("FFDHE2048", CATEGORY_VULNERABLE),
        ("DSA-2048", CATEGORY_VULNERABLE),
        ("ML-KEM-768", CATEGORY_PQC),
        ("ML-DSA-65", CATEGORY_PQC),
        ("SLH-DSA-SHA2-128s", CATEGORY_PQC),
        ("FN-DSA-512", CATEGORY_PQC),
        ("LMS", CATEGORY_PQC),
        ("XMSS", CATEGORY_PQC),
        ("X25519MLKEM768", CATEGORY_HYBRID),
        # OpenSSH names
        ("curve25519-sha256", CATEGORY_VULNERABLE),
        ("curve448-sha512", CATEGORY_VULNERABLE),
        ("diffie-hellman-group14-sha256", CATEGORY_VULNERABLE),
        ("diffie-hellman-group-exchange-sha256", CATEGORY_VULNERABLE),
        ("ecdh-sha2-nistp256", CATEGORY_VULNERABLE),
        ("ssh-ed25519", CATEGORY_VULNERABLE),
        ("ssh-dss", CATEGORY_VULNERABLE),
        ("rsa-sha2-512", CATEGORY_VULNERABLE),
        ("sntrup761x25519-sha512", CATEGORY_HYBRID),
        ("mlkem768x25519-sha256", CATEGORY_HYBRID),
        # FrodoKEM and Classic McEliece (ISO/IEC 18033-2:2006/Amd 2:2026)
        ("FrodoKEM-640-AES", CATEGORY_PQC),
        ("frodo976shake", CATEGORY_PQC),
        ("x25519_frodo640aes", CATEGORY_HYBRID),
        ("p256_frodo640aes", CATEGORY_HYBRID),
        ("Classic McEliece 348864", CATEGORY_PQC),
        ("mceliece6688128", CATEGORY_PQC),
        # TLS names
        ("ECDHE-RSA-AES128-GCM-SHA256", CATEGORY_VULNERABLE),
        ("TLS_AES_256_GCM_SHA384", CATEGORY_SYMMETRIC),
        ("ECDSA-P256+ML-DSA-44", CATEGORY_HYBRID),
        ("AES-256-GCM", CATEGORY_SYMMETRIC),
        ("ChaCha20-Poly1305", CATEGORY_SYMMETRIC),
        ("HMAC-SHA256", CATEGORY_SYMMETRIC),
        ("SuperCrypt-9000", None),
        ("", None),
    ],
)
def test_classify_algorithm(name, expected):
    assert classify_algorithm(name) == expected


def test_example_inventory_scores():
    metrics = {m["metric_id"]: m for m in compute_pqc_metrics(load_example(), weight=0.1)}

    # 6 distinct systems inventoried out of 8
    assert metrics["KM-PQC-01"]["score"] == round(6 / 8, 4)
    # A-01, A-02, A-03 are public-key confidentiality assets; only A-02 is exposed (25 + 3 > 15)
    assert metrics["KM-PQC-02"]["score"] == round(1 - 1 / 3, 4)
    assert metrics["KM-PQC-02"]["details"]["exposed_assets"] == ["A-02"]
    # 5 public-key assets; A-03 (hybrid) and A-05 (ML-DSA) are migrated
    assert metrics["KM-PQC-03"]["score"] == round(2 / 5, 4)

    for metric in metrics.values():
        assert metric["domain"] == "key_management"
        assert metric["evidence"]


def test_symmetric_assets_are_not_counted_as_exposed():
    metrics = compute_pqc_metrics(load_example(), weight=0.1)
    hndl = next(m for m in metrics if m["metric_id"] == "KM-PQC-02")
    assert "A-06" not in hndl["details"]["exposed_assets"]
    assert hndl["details"]["confidentiality_assets"] == 3


def test_mosca_boundary_is_not_exposed():
    inventory = load_example()
    inventory["assets"][1]["data_shelf_life_years"] = 12  # 12 + 3 == 15, not greater
    hndl = compute_pqc_metrics(inventory, weight=0.1)[1]
    assert hndl["details"]["exposed_assets"] == []
    assert hndl["score"] == 1.0


def test_input_is_not_modified():
    inventory = load_example()
    before = copy.deepcopy(inventory)
    compute_pqc_metrics(inventory, weight=0.1)
    assert inventory == before


def test_assumption_source_is_required():
    inventory = load_example()
    inventory["assumptions"]["source"] = " "
    assert any("source" in e for e in validate_inventory(inventory))


def test_unknown_algorithm_is_rejected():
    inventory = load_example()
    inventory["assets"][0]["algorithm"] = "SuperCrypt-9000"
    with pytest.raises(ValueError, match="not recognised"):
        compute_pqc_metrics(inventory, weight=0.1)


def test_more_systems_than_total_is_rejected():
    inventory = load_example()
    inventory["systems_total"] = 3
    assert any("systems_total" in e for e in validate_inventory(inventory))


def test_missing_lifetimes_for_confidentiality_asset_is_rejected():
    inventory = load_example()
    del inventory["assets"][0]["migration_time_years"]
    assert any("migration_time_years" in e for e in validate_inventory(inventory))


def test_inventory_without_confidentiality_assets_is_rejected():
    inventory = load_example()
    inventory["assets"] = [a for a in inventory["assets"] if a["use"] == "signature"]
    assert any("HNDL exposure cannot be assessed" in e for e in validate_inventory(inventory))


def test_metrics_fit_a_valid_assessment():
    assessment = json.loads(
        (EXAMPLE.parent / "assessment-input.json").read_text(encoding="utf-8-sig")
    )
    for metric in assessment["metrics"]:
        metric["weight"] = 0.175  # 4 x 0.175 = 0.70
    assessment["metrics"].extend(compute_pqc_metrics(load_example(), weight=0.1))  # 3 x 0.1 = 0.30
    assert validate_assessment(assessment) == []
    result = score_assessment(assessment)
    assert len(result["metric_results"]) == 7


def test_cli_writes_metrics(tmp_path, capsys):
    output = tmp_path / "pqc-metrics.json"
    assert main([str(EXAMPLE), "--weight", "0.1", "--output", str(output)]) == 0
    metrics = json.loads(output.read_text(encoding="utf-8"))
    assert [m["metric_id"] for m in metrics] == ["KM-PQC-01", "KM-PQC-02", "KM-PQC-03"]


def test_cli_reports_validation_errors(tmp_path, capsys):
    inventory = load_example()
    inventory["assumptions"]["years_to_crqc"] = 0
    path = tmp_path / "bad.json"
    path.write_text(json.dumps(inventory), encoding="utf-8")
    assert main([str(path), "--weight", "0.1"]) == 1
    assert "years_to_crqc" in capsys.readouterr().out


def test_default_format_is_json(capsys):
    assert main([str(EXAMPLE), "--weight", "0.1"]) == 0
    metrics = json.loads(capsys.readouterr().out)
    assert [m["metric_id"] for m in metrics] == ["KM-PQC-01", "KM-PQC-02", "KM-PQC-03"]


def test_table_format_has_one_line_per_metric_and_the_detail(capsys):
    assert main([str(EXAMPLE), "--weight", "0.1", "--format", "table"]) == 0
    lines = capsys.readouterr().out.splitlines()
    metric_lines = [line for line in lines if line.startswith("KM-PQC-")]
    assert len(metric_lines) == 3
    assert "0.67" in metric_lines[1]
    assert "1 of 3 exposed: A-02" in metric_lines[1]
    assert "6 of 8 systems inventoried" in metric_lines[0]
    assert "2 of 5 migrated" in metric_lines[2]


def test_table_format_always_shows_the_crqc_assumption_and_source(tmp_path, capsys):
    inventory = load_example()
    source = "Expert survey 2026, with a long source description that must wrap onto more lines"
    inventory["assumptions"]["source"] = source
    path = tmp_path / "source.json"
    path.write_text(json.dumps(inventory), encoding="utf-8")
    assert main([str(path), "--weight", "0.1", "--format", "table"]) == 0
    # Wrapping can split the text across lines, so compare with whitespace collapsed.
    out = " ".join(capsys.readouterr().out.split())
    assert "Assumption: 15 years until a cryptographically relevant quantum computer" in out
    assert source in out


def test_table_format_fits_an_80_column_terminal(tmp_path, capsys):
    inventory = load_example()
    inventory["assumptions"]["source"] = "A very long source " * 10
    path = tmp_path / "long.json"
    path.write_text(json.dumps(inventory), encoding="utf-8")
    assert main([str(path), "--weight", "0.1", "--format", "table"]) == 0
    lines = capsys.readouterr().out.splitlines()
    assert lines and max(len(line) for line in lines) <= 80


def test_table_format_lists_several_exposed_assets_without_overflow(capsys):
    inventory = load_example()
    for asset in inventory["assets"]:
        if asset["use"] in ("key_establishment", "encryption"):
            asset["data_shelf_life_years"] = 100  # every public-key confidentiality asset exposed
    assert main([str(EXAMPLE), "--weight", "0.1", "--format", "table"]) == 0
    lines = capsys.readouterr().out.splitlines()
    assert max(len(line) for line in lines) <= 80


def test_table_format_with_no_exposed_assets(tmp_path, capsys):
    inventory = load_example()
    inventory["assets"][1]["data_shelf_life_years"] = 1  # 1 + 3 is not greater than 15
    path = tmp_path / "none.json"
    path.write_text(json.dumps(inventory), encoding="utf-8")
    assert main([str(path), "--weight", "0.1", "--format", "table"]) == 0
    out = capsys.readouterr().out
    assert "0 of 3 exposed" in out
    assert "exposed:" not in out


def test_table_format_can_be_written_to_a_file(tmp_path, capsys):
    output = tmp_path / "pqc.txt"
    assert main([str(EXAMPLE), "--weight", "0.1", "--format", "table", "--output", str(output)]) == 0
    assert "KM-PQC-02" in output.read_text(encoding="utf-8")


def test_unknown_format_is_rejected(capsys):
    with pytest.raises(SystemExit):
        main([str(EXAMPLE), "--weight", "0.1", "--format", "xml"])


def test_template_is_valid_json_and_fails_until_filled_in():
    template = Path(__file__).resolve().parents[1] / "templates" / "pqc-inventory-template.json"
    inventory = json.loads(template.read_text(encoding="utf-8"))
    errors = validate_inventory(inventory)
    assert any("years_to_crqc" in e for e in errors)
    assert any("not recognised" in e for e in errors)


def test_healthcare_example_inventory_scores():
    path = EXAMPLE.with_name("pqc-inventory-healthcare.json")
    inventory = json.loads(path.read_text(encoding="utf-8"))

    assert validate_inventory(inventory) == []
    metrics = {m["metric_id"]: m for m in compute_pqc_metrics(inventory, weight=0.1)}
    assert set(metrics) == {"KM-PQC-01", "KM-PQC-02", "KM-PQC-03"}
    assert metrics["KM-PQC-01"]["score"] == round(6 / 8, 4)
    assert metrics["KM-PQC-02"]["score"] == round(1 - 3 / 4, 4)
    assert metrics["KM-PQC-02"]["details"]["exposed_assets"] == [
        "CLINIC-01",
        "CLINIC-03",
        "CLINIC-05",
    ]
    assert metrics["KM-PQC-03"]["score"] == round(2 / 6, 4)
