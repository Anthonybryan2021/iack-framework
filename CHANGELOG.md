# Changelog

All notable changes to this project will be documented in this file.

The format is inspired by Keep a Changelog, and version numbers follow Semantic Versioning.

## [Unreleased]

### Added
- GitHub Actions CI workflow for pytest, package build, and twine validation.
- Repository release policy and semantic versioning guidance.
- `iack.domains.normalize_domain` and tests that run the bundled `examples/` and `assets/data/` inputs through validation and CSF mapping.
- Tests for `scripts/generate-metrics.py`.
- `scripts/generate-metrics.py` exports `meta` (`schemaVersion`, `dataKind`) so consumers such as the IACK Cockpit can tell sample data from assessment data. An input can set `dataKind` itself (for example `"sample"`).

### Changed
- README aligned with current packaged module usage and distribution scope.
- License metadata in `pyproject.toml` is now Apache-2.0, matching the `LICENSE` file. Releases up to 0.2.0 were published to PyPI declaring MIT.
- `confidence_rule` is now optional in assessment input; confidence is derived from the evidence count.
- `scripts/generate-metrics.py` validates its input with `validate_assessment`, exports measured values only (duration, log lines, score delta, findings) and uses the weakest metric confidence as the overall confidence.

### Fixed
- CSF mapping matches domains case-insensitively and maps `Key Management` to Protect. Previously every pillar in `assets/data/assessment-input.json` fell back to Identify.
- Removed the hard-coded minimum of 84 applied to the Integrity pillar when the artifact hash manifest existed.
- Placeholder values presented as measurements (`driftEvents`, `verifiedArtifacts`, `exceptions`, fixed duration and log lines, `scoreDelta`) are now computed, or exported as `null` and listed under `notMeasured`.

## [0.2.0] - 2026-06-04

### Added
- Packaged `src/iack/` distribution with validated build artifacts.
- Documented import-based package usage.

### Validated
- `python -m build`
- `python -m twine check dist/*`
- `pytest` passing locally
