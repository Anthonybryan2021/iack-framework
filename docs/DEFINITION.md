# IACK: Canonical Definition

This page is the single source of truth for what IACK is. The README, the documentation, the website (iack.ai) and any graphic should agree with it. If they do not, this page wins and the other material should be corrected.

## Name

**IACK** stands for **Integrity, Authenticity, Confidentiality, Key Management**: the four security properties the framework assesses.

**Motto:** *Integrate · Analyze · Collaborate · Protect.* The motto describes how IACK is meant to be used. It is not an expansion of the acronym.

## What IACK is

IACK is an open-source framework for **evidence-based security assessment**. An assessor describes a system as a set of metrics. Each metric belongs to a pillar and has:

- a score between 0 and 1;
- a weight;
- a pass threshold;
- at least one evidence reference.

IACK validates that input and scores it with an explicit, documented formula. It produces results that are repeatable, interpretable and auditable.

## The four pillars

| Pillar | Question it answers | Example metrics |
|---|---|---|
| **Integrity** | Is the system and its data in the state it should be? | File integrity monitoring, configuration drift, change control coverage |
| **Authenticity** | Can identities, requests and artifacts be trusted to come from where they claim? | MFA coverage, service identity verification, signed releases |
| **Confidentiality** | Is sensitive data exposed only to those who should see it? | Encryption at rest and in transit, access reviews, data classification |
| **Key Management** | Are cryptographic keys generated, stored, rotated and retired with discipline? | Key rotation age, KMS policy coverage, key access logging |

Assessments may also include `governance` and `asset_management` metrics, which support the pillars. They are not pillars themselves.

## What IACK does

- **Validates the input.** It checks that required fields are present, that scores, weights and thresholds are within [0, 1], that weights sum to 1, and that every metric cites evidence. Input that fails validation is not scored.
- **Scores with an explicit formula.** The overall score is the weighted sum of metric scores. A metric passes when its score is at or above its threshold. Confidence comes from the number of evidence references: high with 3 or more, medium with 2, low with 1.
- **Classifies the run.** The run is Passed, Review or Action Required. Each pillar is placed in a band: good, watch or action.
- **Maps results** to NIST CSF 2.0 functions and to MITRE ATT&CK techniques.
- **Keeps a record.** It records run history, formula changes and SHA-256 hashes of the published outputs, so any change to them is detectable.

## What IACK does not do

- **It does not measure systems by itself.** Scores are assessed values supplied by the assessor. IACK aggregates and checks them.
- **It does not verify evidence.** It requires every metric to cite evidence, but it does not confirm that the evidence exists or is correct.
- **It does not make results true.** Results are only as accurate as the assessed values and the evidence behind them. IACK makes them transparent and checkable.
- **It does not correlate events, detect threats or use AI.**

## Research directions (not implemented)

These ideas are under study. They must not be presented as current capabilities.

- **Post-quantum readiness:** Key Management metrics for exposure to "harvest now, decrypt later" risk, such as an inventory of quantum-vulnerable algorithms and the status of migration to post-quantum cryptography.
- **AI-assisted forecasting and anomaly detection.**
- **Mapping to MITRE D3FEND.**

## Earlier drafts

Early drafts of IACK described a different model, with an Availability pillar, a confidentiality proxy I(t) × A(t), and "quantum-safe" and "AI-driven" real-time measurement. That model was never implemented. It is superseded by this definition.
