# IACK architecture

This page describes how IACK is built: its modules, what each one is responsible for, and how data flows between them. For **what** IACK is and does, see the canonical definition in [DEFINITION.md](DEFINITION.md).

## Overview

IACK takes **files written by an assessor** and turns them into **checked, scored, traceable results**. It never measures systems itself: every score, weight and evidence reference comes from the input.

There are two inputs:

- an **assessment**: metrics with a score, weight, threshold and evidence, each in one of the four pillars;
- an optional **cryptographic inventory**, which `iack-pqc` turns into three Key Management metrics.

```mermaid
flowchart LR
    A[/"Assessment JSON<br/>(assessor's scores, weights,<br/>thresholds, evidence)"/] --> V["validators<br/>assessment_validator"]
    V -- "invalid: list of errors, nothing scored" --> X(["Stop"])
    V -- valid --> S["metrics.model<br/>score_assessment"]
    S --> ST["metrics.status<br/>run state · pillar scores · bands"]
    S --> M["mappings.csf_mapping<br/>NIST CSF 2.0 functions"]
    S --> R["outputs.report_writer<br/>JSON · CSV · Markdown"]

    P[/"Cryptographic inventory JSON<br/>(algorithms, shelf life,<br/>migration time, CRQC assumption)"/] --> Q["metrics.pqc<br/>classify · validate · compute"]
    Q --> KM["KM-PQC-01..03<br/>Key Management metrics"]
    KM -. "added to the assessment<br/>by the assessor" .-> A

    ST --> E["scripts/generate-metrics.py<br/>metrics export"]
    E --> H["assets/data<br/>current metrics · run history"]
    H --> T["scripts/verify-artifacts.py<br/>SHA-256 manifest"]
    H --> C["IACK Cockpit<br/>(separate repository)"]
```

## Modules

All code is in `src/iack/`. Each command-line tool is a thin `main()` around one module.

| Module | Responsibility | Command |
|---|---|---|
| `domains.py` | The four pillar names, their display names, and normalising the `domain` field of a metric. | – |
| `validators/assessment_validator.py` | Checks an assessment before anything is scored: required fields, scores, weights and thresholds in [0, 1], weights summing to 1, at least one evidence reference per metric. Returns every error; **invalid input is never scored**. | `iack-validate` |
| `metrics/model.py` | The scoring formula: overall score = weighted sum of metric scores; a metric passes when score ≥ threshold; confidence from the number of evidence references (3+ high, 2 medium, 1 low). | `iack-score` |
| `metrics/status.py` | Rules shared by every consumer: the run state (Passed, Review, Action Required), each pillar's score (weighted average of its metrics) and its band (good, watch, action, or not measured). | – |
| `metrics/pqc.py` | Post-quantum readiness: classifies algorithm names ([how](algorithm-classification.md)), validates the inventory, and computes inventory coverage, harvest-now-decrypt-later exposure (Mosca's inequality) and migration progress. | `iack-pqc` |
| `mappings/csf_mapping.py` | Adds the NIST CSF 2.0 functions related to each pillar to a scored result. | `iack-map-csf` |
| `outputs/report_writer.py` | Writes a scored result as JSON, CSV and Markdown in `data/output/`. | `iack-report` |

### Boundaries

- **Only `validators` decides whether input is acceptable.** The other modules assume valid input.
- **Only `metrics/model.py` scores**, and **only `metrics/status.py` classifies** a result. The exporter, the cockpit and the validation study analysis all reuse these rules instead of re-implementing them, so a result is classified the same way everywhere.
- **`metrics/pqc.py` is self-contained.** It produces metrics in the same format as an assessment; the assessor adds them to the assessment and rebalances the weights.
- **Mappings and reports only read** a scored result. They never change scores.

## Scripts and published data

The scripts in `scripts/` are not part of the installed package. They produce and protect the data published with the repository.

| Script | Role |
|---|---|
| `generate-metrics.py` | Validates and scores `assets/data/assessment-input.json` with the modules above, and writes the export in `outputs/metrics-output.json`. Values it cannot know are written as `null` and listed under `notMeasured`, never invented. |
| `run-iack-pipeline.ps1` | Windows pipeline: runs the exporter, updates `assets/data/current-metrics.json`, and appends the run to `assets/data/validation-history.json`. |
| `generate-mitre-mapping.py` | Relates the current pillar results to MITRE ATT&CK techniques, from the rules in `assets/data/iack-attack-rules.json`. |
| `verify-artifacts.py` | Records and checks SHA-256 hashes of the published outputs in `assets/data/iack-artifact-hashes.txt`, so any change to them is detectable. CI runs it on every change. |

The [IACK Cockpit](https://github.com/Anthonybryan2021/iack-cockpit) is a separate, static dashboard that displays the export. It calculates nothing itself.

## Quality checks

Every pull request runs, in GitHub Actions:

- the test suite (`pytest`), including tests that keep the documentation in sync with the code (for example, the algorithm table);
- the linter (`ruff`);
- a package build;
- the artifact integrity check.

A release is published to PyPI only from a tag that matches the version in `pyproject.toml`, after the tests pass again.

## Other parts of the repository

| Path | Contents |
|---|---|
| `examples/` | Example assessment, expected output and post-quantum inventories. |
| `templates/` | Starting points for your own inventory. |
| `docs/` | The canonical definition, guides, this page and the Spanish translation. |
| `validation-study/` | Validation study 1: protocol, fictional scenario, templates and analysis. Independent of the package. |
