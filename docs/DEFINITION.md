# IACK: Canonical Definition

> Versión en español: [docs/es/DEFINICION.md](es/DEFINICION.md). If the two differ, this English version prevails.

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
- **Assesses post-quantum readiness** as part of Key Management, from a cryptographic inventory (see below).
- **Keeps a record.** It records run history, formula changes and SHA-256 hashes of the published outputs, so any change to them is detectable.

## Post-quantum readiness (Key Management)

`iack-pqc` turns a cryptographic inventory into three Key Management metrics:

| Metric | Score |
|---|---|
| **KM-PQC-01** Cryptographic inventory coverage | Systems inventoried ÷ total systems |
| **KM-PQC-02** Harvest-now-decrypt-later exposure | 1 − (exposed assets ÷ public-key assets protecting confidentiality) |
| **KM-PQC-03** Post-quantum migration progress | Post-quantum or hybrid assets ÷ public-key assets |

See [How algorithms are classified](algorithm-classification.md) for the recognition order, token table and examples.

- **Algorithm classification** follows NIST FIPS 203, 204 and 205 (ML-KEM, ML-DSA, SLH-DSA), SP 800-208 (LMS, XMSS) and NIST IR 8547. IR 8547 deprecates quantum-vulnerable public-key algorithms (RSA, DH, ECDH, DSA, ECDSA, EdDSA) after 2030 and disallows them after 2035.
- **Not treated as quantum-vulnerable:** symmetric algorithms and hashes (AES, ChaCha20, SHA-2, SHA-3, HMAC).
- **Hybrid schemes** (for example X25519MLKEM768) count as migrated. So does `sntrup761x25519-sha512`, the OpenSSH hybrid built on Streamlined NTRU Prime, even though NTRU Prime is not a NIST standard. FrodoKEM and Classic McEliece, which are standardized in ISO/IEC 18033-2:2006/Amd 2:2026 but not by NIST, are also recognised as post-quantum.
- **Unrecognised algorithms** are rejected, not guessed.
- **Exposure** uses Mosca's inequality. An asset is exposed when it uses a quantum-vulnerable algorithm for key establishment or encryption, and the data's shelf life plus the migration time is greater than the years until a cryptographically relevant quantum computer (CRQC).
- **Signatures** are not exposed to harvest-now-decrypt-later, so they count towards migration progress only.
- **The CRQC timeline is an assumption the assessor must state, with its source.** IACK does not predict it, and an inventory without a source is rejected.

Limits:

- The metrics are only as accurate as the inventory.
- IACK does not discover cryptography in systems.
- It does not test implementations.
- It does not verify the evidence cited for each asset.

## What IACK does not do

- **It does not measure systems by itself.** Scores are assessed values supplied by the assessor. IACK aggregates and checks them.
- **It does not verify evidence.** It requires every metric to cite evidence, but it does not confirm that the evidence exists or is correct.
- **It does not make results true.** Results are only as accurate as the assessed values and the evidence behind them. IACK makes them transparent and checkable.
- **It does not correlate events, detect threats or use AI.**

## Research directions (not implemented)

These ideas are under study. They must not be presented as current capabilities.

- **AI-assisted forecasting and anomaly detection.**
- **Mapping to MITRE D3FEND.**

## Earlier drafts

Early drafts of IACK described a different model, with an Availability pillar, a confidentiality proxy I(t) × A(t), and "quantum-safe" and "AI-driven" real-time measurement. That model was never implemented. It is superseded by this definition.
