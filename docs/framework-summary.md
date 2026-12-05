# IACK Framework Summary

**IACK** stands for **Integrity, Authenticity, Confidentiality, Key Management**.

**Motto:** *Integrate · Analyze · Collaborate · Protect.*

IACK is an open-source framework for evidence-based security assessment. Every metric carries:

- a score;
- a weight;
- a pass threshold;
- the evidence behind it.

IACK validates the input and scores it with an explicit formula. The results are repeatable, interpretable and auditable, and they are only as accurate as the assessed values and evidence they are built on.

The full definition, including what IACK does not do and which ideas are still research, is in [DEFINITION.md](DEFINITION.md).

## Purpose

Make security assessments measurable, comparable over time, and traceable to evidence.

## Current capabilities

- Input validation: required fields, ranges, weights that sum to 1, and evidence present.
- Weighted scoring, threshold pass/fail, and evidence-based confidence.
- Run states (Passed, Review, Action Required) and pillar bands (good, watch, action).
- NIST CSF 2.0 function mapping and MITRE ATT&CK technique mapping.
- Post-quantum readiness for Key Management, from a cryptographic inventory: inventory coverage, harvest-now-decrypt-later exposure (Mosca's inequality, with a stated CRQC assumption), and migration progress.
- Run history, formula changelog, and a SHA-256 manifest of published outputs.

## Research directions (not implemented)

- AI-assisted forecasting and anomaly detection.
- MITRE D3FEND mapping.

> Earlier drafts of this summary described a model with an Availability pillar and a confidentiality proxy I(t) × A(t). That model was never implemented and is superseded by [DEFINITION.md](DEFINITION.md).
