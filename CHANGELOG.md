# Changelog

All notable changes to this project will be documented in this file.

The format is inspired by Keep a Changelog, and version numbers follow Semantic Versioning.

## [Unreleased]

### Added
- GitHub Actions CI workflow for pytest, package build, and twine validation.
- Repository release policy and semantic versioning guidance.
- `scripts/verify-artifacts.py` to record and verify SHA-256 hashes of published artifacts, with tests and a CI check.

### Changed
- README aligned with current packaged module usage and distribution scope.
- The pipeline now verifies the previous run's artifacts against the manifest before regenerating them, and generates the MITRE mapping and manifest before committing, so they are included in the commit.
- The artifact manifest uses repo-relative paths and LF-normalised hashes, so it verifies on any machine.

### Fixed
- Removed a hardcoded floor that raised the Integrity pillar to at least 84 whenever the artifact manifest existed. The Integrity pillar now reports the assessed score.
- The artifact integrity gate no longer compares files against hashes it had just computed from the same files, which always passed.
- `formula-changelog.json` contained only `[null]`; it now records the Integrity scoring change.

## [0.2.0] - 2026-06-04

### Added
- Packaged `src/iack/` distribution with validated build artifacts.
- Documented import-based package usage.

### Validated
- `python -m build`
- `python -m twine check dist/*`
- `pytest` passing locally
