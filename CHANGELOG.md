# Changelog

All notable changes to this project will be documented in this file.

The format is inspired by Keep a Changelog, and version numbers follow Semantic Versioning.

## [Unreleased]

### Fixed
- Pillar scores in the metrics export used only the **last** metric of each pillar. When a pillar had several metrics, the others were ignored. A pillar's score is now the weighted average of all its metrics, with weights normalised within the pillar. Published results do not change for assessments with one metric per pillar, including the bundled input.

### Added
- `docs/architecture.md` now documents the real architecture: the modules, what each one is responsible for, the boundaries between them, and how data flows from an assessment or inventory to the published results. The old folder-tree diagrams are removed.
- Validation study 1, Amendment 2 (before any data collection): clarifications from a dry run (`validation-study/pilot/DRY-RUN.md`). Participants use only the 9 system names and record each part of a TLS 1.2 cipher suite once. Provider-run systems are in scope, and unverified third-party statements count as `declarative`. A new `analysis/check_submission.py` lets participants check their files before submitting.
- Validation study 1: `validation-study/CLARIFICATIONS.md`, a public log of answers to participants' questions about the scenario. First entry: the 3 break-glass accounts in E-06 are in addition to the 120 active accounts.
- Validation study 1, Amendment 4 (before any data collection): changes from the human pilot (`validation-study/pilot/PILOT.md`). The time estimate is now 3 to 5 hours; Part 2 uses the longest retention of the data a connection protects; a new `scenario/ALGORITHMS.md` explains algorithm names, tested against `iack-pqc`; each metric has a fixed coverage unit, checked by `check_submission.py`; E-09 states its source; the 0.25 anchor covers gaps in both coverage and operation.
- Validation study 1, Amendment 3 (before any data collection): the GRC reviewer's review of the evidence-level grid. `documented` needs a named owner and a date; `observed` and `tested` record their scope in a new `coverage` field; `tested` needs a full cycle with findings followed up; the contradiction rule is clarified with an example. The analysis separates disagreements caused by a different counted scope.
- Validation study 1, Amendment 1 (before any data collection): four evidence levels (`declarative`, `documented`, `observed`, `tested`) that cap the score. Participants record the level, and the analysis reports agreement on levels, scores above the cap, how many disagreements come from different levels versus judgement, and a sensitivity check without the participant who reviewed the guide.
- Spanish translation of the canonical definition: `docs/es/DEFINICION.md`. The English `docs/DEFINITION.md` prevails if they differ, and it links to the translation.
- `iack-pqc --format table`: a readable, 80-column table of the three Key Management metrics, with the CRQC assumption and its source. The default `--format json` output is unchanged.
- `validation-study/`: package for IACK validation study 1. It contains a pre-registered protocol, a fictional scenario with 14 evidence files, a scoring guide, participant templates, a questionnaire, and an analysis script. The script computes ICC(2,1), Fleiss' kappa, run state and band agreement, evidence overlap and post-quantum inventory spread, and is tested against published examples.
- `iack.metrics.status`: `run_state`, `pillar_status` and `pillar_scores`, shared by the exporter and other consumers such as the validation study analysis.
- `iack-pqc` now recognises FrodoKEM and Classic McEliece, including the hybrid names used by OpenSSL's oqs-provider (for example `x25519_frodo640aes`). Both are standardized in ISO/IEC 18033-2:2006/Amd 2:2026. BIKE is not added, because NIST chose HQC over it and no published standard was found; this is open on #52. Hybrids such as `x25519_mceliece348864` were previously classified as quantum-vulnerable and are now hybrid.

## [0.3.2] - 2026-12-05

### Notes
- The first attempt to release `v0.3.2` was stopped by the publish workflow, because `pyproject.toml` still said `0.3.1`. Nothing was uploaded to PyPI. This release bumps the version and is published from the corrected tag.

### Added
- `iack.domains`: shared pillar names and domain normalisation, used by the CSF mapping and the exporter.
- README Quickstart, using the PyPI package and the example input.
- Post-quantum readiness guide (`docs/guides/pqc-readiness-quickstart.md`) and inventory template (`templates/pqc-inventory-template.json`). The template fails validation until it is filled in.

### Changed
- `CONTRIBUTING.md` rewritten to match the canonical definition. It sets out the integrity rule (nothing may look like a measurement unless it is measured), ways to help, development setup and workflow, and the licensing of contributions.

### Fixed
- `scripts/generate-metrics.py` no longer exports values that look like measurements but are not:
  - It used a fixed `duration` ("00:00:05") and a fixed `scoreDelta` ("+0.0%").
  - Its `[PASS]` log lines were fixed text.
  - `driftEvents` was always 0, and `verifiedArtifacts` and `exceptions` were metric counts labelled as artifact counts.
  - Duration and score delta are now computed. Unmeasured values are `null` and listed under `notMeasured`. Log lines describe the checks that ran.
  - Overall confidence is now the lowest metric confidence, instead of `high` whenever nothing failed.
  - Ported from #40.
- The exporter now validates its input. `assets/data/assessment-input.json` now declares `confidence_rule: evidence_count` on each metric, which the schema requires.
- `iack-pqc` misclassified several common SSH algorithm names:
  - `curve25519-sha256`, `curve448-sha512` and `diffie-hellman-group*` were counted as symmetric, so quantum-vulnerable key exchanges were left out of exposure and migration progress.
  - `sntrup761x25519-sha512`, the OpenSSH post-quantum hybrid, was counted as quantum-vulnerable.
  - `ssh-dss` was not recognised.
  - All are now classified correctly, with tests.

## [0.3.1] - 2026-12-05

### Fixed
- License metadata. `pyproject.toml` declared MIT while the `LICENSE` file is the Apache License 2.0, so PyPI showed MIT for 0.2.0 and 0.3.0. Metadata now declares `Apache-2.0`.

### Added
- `NOTICE` file with the copyright and attribution that redistributors must keep (Apache License 2.0, Section 4(d)).
- `CITATION.cff`, so the repository can be cited.
- Copyright and SPDX license headers in all package source files.
- License, copyright, trademark and citation sections in the README.

## [0.3.0] - 2026-12-05

### Added
- Post-quantum readiness metrics for Key Management (`iack.metrics.pqc`, `iack-pqc`): cryptographic inventory coverage, harvest-now-decrypt-later exposure using Mosca's inequality with an assessor-stated CRQC assumption, and post-quantum migration progress. Algorithm classification follows NIST FIPS 203/204/205, SP 800-208 and IR 8547. Example in `examples/pqc-inventory.json`.
- `docs/DEFINITION.md`: canonical definition of IACK (Integrity, Authenticity, Confidentiality, Key Management), the motto, what IACK does and does not do, and research directions that are not implemented.
- NIST CSF mapping for the `key_management` domain (Protect). Key Management metrics previously fell back to the default "Identify" mapping.
- GitHub Actions CI workflow for pytest, package build, and twine validation.
- Repository release policy and semantic versioning guidance.
- `scripts/verify-artifacts.py` to record and verify SHA-256 hashes of published artifacts, with tests and a CI check.

### Changed
- CSF mapping normalises domain names, so "Key Management", "key-management" and "key_management" map the same way.
- `docs/framework-summary.md` rewritten to match the canonical definition. It previously described an unimplemented model (Availability pillar, confidentiality proxy, "quantum-safe" and "AI-driven" claims). The file is now UTF-8.
- README states the definition, motto and limits, and documents the CLI commands, which already exist.
- README aligned with current packaged module usage and distribution scope.
- The pipeline now verifies the previous run's artifacts against the manifest before regenerating them, and generates the MITRE mapping and manifest before committing, so they are included in the commit.
- The artifact manifest uses repo-relative paths and LF-normalised hashes, so it verifies on any machine.

### Fixed
- Removed a hardcoded floor that raised the Integrity pillar to at least 84 whenever the artifact manifest existed. The Integrity pillar now reports the assessed score.
- The artifact integrity gate no longer compares files against hashes it had just computed from the same files, which always passed.
- `formula-changelog.json` contained only `[null]`; it now records the Integrity scoring change.

### Notes
- The GitHub release tagged `v0.2.1` (2026-05-22) published the package to PyPI as version `0.2.0`, because `pyproject.toml` had not been updated. There is no `0.2.1` package. The publish workflow now refuses to publish when the release tag and the package version differ, and runs the tests first.

## [0.2.0] - 2026-06-04

### Added
- Packaged `src/iack/` distribution with validated build artifacts.
- Documented import-based package usage.

### Validated
- `python -m build`
- `python -m twine check dist/*`
- `pytest` passing locally
