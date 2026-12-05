# Metrics to assess

Score each metric from **0** to **1**, using the anchors below. Any value in between is allowed, for example 0.6.

In the `evidence` list, cite the IDs of the evidence files you relied on, such as `"E-01"`. Cite only evidence that actually influenced your score.

**Weights and thresholds are fixed by the study.** Every metric has weight 0.125 and threshold 0.7. Do not change them, because the study compares scores, not weighting choices.

## Scoring anchors

| Score | Meaning |
|---|---|
| **1.0** | Fully in place across the whole scope; the evidence shows it working; no material gaps |
| **0.75** | In place, with minor gaps that have limited impact |
| **0.5** | Partly in place; significant gaps in coverage or operation |
| **0.25** | Minimal or ad hoc; exists on paper or in a small part of the scope |
| **0.0** | Absent, or the evidence contradicts it |

Two things count: **coverage** (how much of the scope) and **operation** (whether it actually works and is followed). A control that is deployed but never reviewed is not fully in place.

## The eight metrics

| ID | Pillar (`domain`) | Metric | What to judge |
|---|---|---|---|
| **I-1** | `integrity` | File integrity monitoring | Are critical systems covered by FIM, and are its alerts reviewed? |
| **I-2** | `integrity` | Configuration change control | Are changes approved and recorded, and is configuration drift detected and fixed? |
| **A-1** | `authenticity` | Multi-factor authentication | Is MFA enforced for staff, administrators and remote access, and how strong is it? |
| **A-2** | `authenticity` | Service-to-service authentication | Do systems authenticate each other with strong, managed credentials? |
| **C-1** | `confidentiality` | Encryption at rest | Is sensitive data encrypted where it is stored? |
| **C-2** | `confidentiality` | Access reviews | Is access to sensitive data reviewed regularly, and are findings acted on? |
| **K-1** | `key_management` | Key rotation and lifecycle | Are keys and certificates rotated, and retired keys handled? |
| **K-2** | `key_management` | Key access control and logging | Is access to keys restricted and logged, and are the logs kept? |
