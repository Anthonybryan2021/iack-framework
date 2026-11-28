"""The inputs shipped in the repository must validate and map to CSF without fallbacks."""

import json
from pathlib import Path

import pytest

from iack.mappings.csf_mapping import apply_csf_mapping
from iack.metrics.model import score_assessment
from iack.validators.assessment_validator import validate_assessment

ROOT = Path(__file__).resolve().parents[1]
BUNDLED_INPUTS = [
    ROOT / "examples" / "assessment-input.json",
    ROOT / "assets" / "data" / "assessment-input.json",
]


def load(path):
    return json.loads(path.read_text(encoding="utf-8-sig"))


@pytest.mark.parametrize("path", BUNDLED_INPUTS, ids=lambda p: str(p.relative_to(ROOT)))
def test_bundled_input_passes_validation(path):
    assert validate_assessment(load(path)) == []


@pytest.mark.parametrize("path", BUNDLED_INPUTS, ids=lambda p: str(p.relative_to(ROOT)))
def test_bundled_input_never_uses_the_default_csf_mapping(path):
    mapped = apply_csf_mapping(score_assessment(load(path)))

    for metric in mapped["metric_results"]:
        assert "Default mapping used" not in metric["rationale"], metric["domain"]


@pytest.mark.parametrize(
    ("domain", "function"),
    [
        ("Integrity", "Detect"),
        ("Authenticity", "Protect"),
        ("Confidentiality", "Protect"),
        ("Key Management", "Protect"),
        ("key-management", "Protect"),
        ("key_management", "Protect"),
    ],
)
def test_csf_mapping_is_case_and_separator_insensitive(domain, function):
    mapped = apply_csf_mapping({"metric_results": [{"domain": domain}]})

    assert mapped["metric_results"][0]["csf_function"] == function
