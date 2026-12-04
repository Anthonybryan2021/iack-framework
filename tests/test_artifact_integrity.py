import importlib.util
import json
from pathlib import Path

SCRIPT = Path(__file__).resolve().parents[1] / "scripts" / "verify-artifacts.py"
spec = importlib.util.spec_from_file_location("verify_artifacts", SCRIPT)
verify_artifacts = importlib.util.module_from_spec(spec)
spec.loader.exec_module(verify_artifacts)


def make_artifacts(root: Path) -> None:
    for index, artifact in enumerate(verify_artifacts.ARTIFACTS):
        path = root / artifact
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(f'{{"artifact": {index}}}\n', encoding="utf-8")


def test_written_manifest_verifies(tmp_path):
    make_artifacts(tmp_path)
    assert verify_artifacts.write_manifest(tmp_path) == []
    assert verify_artifacts.verify_manifest(tmp_path) == []


def test_manifest_uses_relative_paths(tmp_path):
    make_artifacts(tmp_path)
    verify_artifacts.write_manifest(tmp_path)
    manifest = (tmp_path / verify_artifacts.MANIFEST).read_text(encoding="utf-8")
    assert str(tmp_path) not in manifest
    assert "outputs/metrics-output.json" in manifest


def test_modified_artifact_fails(tmp_path):
    make_artifacts(tmp_path)
    verify_artifacts.write_manifest(tmp_path)
    target = tmp_path / verify_artifacts.ARTIFACTS[1]
    target.write_text('{"artifact": "tampered"}\n', encoding="utf-8")
    errors = verify_artifacts.verify_manifest(tmp_path)
    assert errors == [f"hash mismatch: {verify_artifacts.ARTIFACTS[1].as_posix()}"]


def test_missing_artifact_fails(tmp_path):
    make_artifacts(tmp_path)
    verify_artifacts.write_manifest(tmp_path)
    (tmp_path / verify_artifacts.ARTIFACTS[0]).unlink()
    errors = verify_artifacts.verify_manifest(tmp_path)
    assert errors == [f"missing artifact: {verify_artifacts.ARTIFACTS[0].as_posix()}"]


def test_missing_manifest_fails(tmp_path):
    make_artifacts(tmp_path)
    errors = verify_artifacts.verify_manifest(tmp_path)
    assert errors and errors[0].startswith("manifest not found")


def test_line_endings_do_not_change_hash(tmp_path):
    lf = tmp_path / "lf.json"
    crlf = tmp_path / "crlf.json"
    lf.write_bytes(b'{\n  "a": 1\n}\n')
    crlf.write_bytes(b'{\r\n  "a": 1\r\n}\r\n')
    assert verify_artifacts.file_hash(lf) == verify_artifacts.file_hash(crlf)


def test_repository_artifacts_match_manifest():
    assert verify_artifacts.verify_manifest() == []


def test_generate_metrics_has_no_hardcoded_scores():
    source = (SCRIPT.parent / "generate-metrics.py").read_text(encoding="utf-8")
    assert "IACK_INTEGRITY_SCORE_PATCH" not in source
    assert "max(domain_scores" not in source


def test_mitre_mapping_uses_validated_or_review():
    path = SCRIPT.parents[1] / "assets" / "data" / "iack-mitre-mapping.json"
    mapping = json.loads(path.read_text(encoding="utf-8-sig"))
    assert {item["status"] for item in mapping["items"]} <= {"Validated", "Review"}
