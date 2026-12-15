# IACK validation study 1: protocol

**Status:** pre-registered. This protocol and the analysis code in `analysis/` are committed to the repository **before** any participant data is collected. Changes made after data collection starts will be listed in a "Deviations" section of the results, with reasons.

## 1. Question

IACK's scoring is deterministic: the same input always gives the same output. Whether different people **produce similar inputs** from the same evidence has not been tested. This study asks:

1. How much do independent assessors' metric scores agree for the same organisation and evidence?
2. Do they reach the same pass/fail results, run state and pillar bands?
3. Which metrics, evidence or instructions cause the most disagreement?
4. How much do post-quantum inventories built from the same discovery outputs differ, and how much does that change the `iack-pqc` results?

The study measures **agreement between assessors**, not accuracy. There is no answer key.

## 2. Design

- **Scenario:** a fictional organisation (`scenario/ORGANIZATION.md`) with 14 evidence files. The evidence includes realistic partial gaps, so scoring requires judgement.
- **Part 1:** eight metrics, two per pillar (`scenario/METRICS.md`). Weights (0.125 each) and thresholds (0.7) are fixed, so only scores and cited evidence vary.
- **Part 2:** a post-quantum inventory built from E-13 and E-14, with `systems_total = 9` and `years_to_crqc = 15` fixed. The CRQC value is a study parameter, not a prediction.
- **Independence:** participants work alone and do not discuss the scenario until the study closes (`README.md`). Answers to clarification questions are sent to all participants.
- **Pilot:** one or two people complete the full task first, to check the time estimate and remove ambiguities that are not intended. Pilot data is not included in the results. Any change to the scenario after the pilot is recorded as a deviation.

## 3. Participants

- **Target:** 8 to 12 participants with hands-on experience in security assessment, audit, GRC, or cryptography and key management.
- **Minimum for analysis:** 5 complete submissions.
- **Recruitment:** an open call on the project's GitHub Discussions and the maintainer's professional network. Participants are volunteers and are not paid.
- **Exclusion:** submissions that fail `iack-validate` after one request to fix them; submissions where the participant reports having discussed the scenario with another participant.

## 4. Data collected

- `assessment.json`: eight scores and their cited evidence IDs.
- `pqc-inventory.json`: the participant's inventory.
- Questionnaire answers (`QUESTIONNAIRE.md`), including experience and time spent.

Submissions are stored privately under participant codes. Raw submissions are not published. Anonymised scores (participant code replaced by `P01`, `P02`, …) are published with the results, unless a participant withdraws.

## 5. Analysis plan

Everything below is computed by `analysis/analyze.py`, which is published now.

### Part 1: metric scores

| Measure | What it shows |
|---|---|
| Per metric: mean, standard deviation, minimum, maximum, range, interquartile range | Where assessors disagree most |
| **ICC(2,1)**: two-way random effects, absolute agreement, single rater (Shrout & Fleiss, 1979) across the 8 metrics × all assessors | Overall agreement on scores |
| **Fleiss' kappa** on pass/fail (score ≥ 0.7) across the 8 metrics | Agreement on pass/fail decisions |
| Share of assessors who reach the most common **run state** (Passed / Review / Action Required) | Agreement on the overall result |
| Per pillar: share of assessors who reach the most common **band** (good / watch / action) | Agreement on pillar status |
| Per metric: mean pairwise **Jaccard similarity** of cited evidence | Whether assessors rely on the same evidence |

### Part 2: post-quantum inventory

| Measure | What it shows |
|---|---|
| Per KM-PQC metric: mean, standard deviation, range | How much inventory choices change the result |
| Number of assets per inventory (min, median, max) | How differently people define an asset |
| Per algorithm and use: how many assessors recorded it, and the spread of `data_shelf_life_years` and `migration_time_years` they gave | Which judgements drive the differences |

### Interpretation thresholds (fixed in advance)

- **ICC:** below 0.50 poor; 0.50 to 0.75 moderate; 0.75 to 0.90 good; above 0.90 excellent (Koo & Li, 2016).
- **Fleiss' kappa:** below 0 poor (agreement below chance); 0 to 0.20 slight; 0.21 to 0.40 fair; 0.41 to 0.60 moderate; 0.61 to 0.80 substantial; above 0.80 almost perfect (Landis & Koch, 1977).
- **Practical threshold:** a metric whose scores have a standard deviation above **0.15**, or whose pass/fail split is closer than 70/30, is flagged as needing clearer guidance.

With 8 metrics and around 10 assessors, the ICC estimate is imprecise. It is reported with this caveat and is not treated as a definitive reliability figure.

## 6. Outcomes and publication

- The results, the anonymised data and the analysis output are published in this repository under `validation-study/results/`, **whatever they show**. That includes poor agreement.
- Metrics or instructions flagged by the analysis lead to concrete issues for the next IACK version.
- Participants are credited by name if they choose, or remain anonymous.

## 7. Ethics and privacy

- The scenario is fictional. No real organisation's data is used.
- Participants can withdraw their data until the results are published.
- Contact details are used only to run the study and are not published.

## 8. Amendments

### Amendment 1: evidence levels (2026-12-06, before any data was collected)

**Reason.** A GRC reviewer pointed out that two auditors can read the same evidence and reach different scores if the scale does not say what counts as sufficient, partial or merely declarative evidence. The original guide graded coverage and operation, but not the kind of evidence.

**Change.**

- `scenario/METRICS.md` adds four **evidence levels**: `declarative`, `documented`, `observed` and `tested`. Each sets a maximum score (0.25, 0.5, 0.75 and 1.0). The examples are generic, not taken from the scenario.
- Participants record the strongest level for each metric in a new `evidence_level` field.
- The questionnaire adds question 9a, on how easy the levels were to apply.

**Added measures**, computed by `analysis/analyze.py`:

| Measure | What it shows |
|---|---|
| Per metric: how many assessors chose each level, and **Fleiss' kappa** on the level | Whether assessors accept the same level of evidence |
| Scores **above the cap** for the level the assessor recorded | Whether the rule was applied. These are reported, not corrected. |
| For each pair of assessors and metric whose scores differ by more than 0.15: whether their levels **differ** (an evidence-level disagreement) or **match** (a judgement disagreement) | Where disagreement comes from |

A metric without a valid `evidence_level` is left out of these three measures only. Its score is still analysed.

**Disclosure.** The reviewer also takes part as an assessor. Their data is analysed like everyone else's. The report states which participant code reviewed the guide, and repeats the Part 1 analysis without that participant (`--exclude CODE`), as a sensitivity check.

### Amendment 2: clarifications from the dry run (2026-12-06, before any data was collected)

**Reason.** A dry run of the full task (`pilot/DRY-RUN.md`) found two problems and three unclear instructions that would cause disagreement nobody intended.

**Change.**

- **System names:** `README.md` requires the 9 system names from ORGANIZATION.md. In the dry run, recording the internal CA as its own system inflated inventory coverage from 7 to 8 of 9.
- **TLS 1.2 cipher suites:** `README.md` explains that a name such as `ECDHE-RSA-…` contains one key establishment and one signature, each recorded once.
- **Provider-run systems:** `METRICS.md` states that they are in scope, and that "n/a, provider-managed" is a gap in the evidence, not coverage.
- **Third-party statements:** `METRICS.md` states that a vendor's or auditor's claim, without the report's scope, period and result, is `declarative`.
- **Check script:** a new `analysis/check_submission.py` lets participants check their files before submitting: IACK validation, `evidence_level`, score caps, fixed values and system names.

**Unchanged:** the scenario, the evidence files, the metrics and the analysis plan.

**Still required:** the dry run cannot confirm how long the task takes, so the human pilot in §2 is still needed before recruitment.

### Amendment 3: evidence-level grid review (2026-12-06, before any data was collected)

**Reason.** The GRC reviewer from Amendment 1 reviewed the evidence-level grid, level by level. The main concern: assessors at the same level can still diverge if `observed` and `tested` do not say what coverage means, because two assessors can read the same export against different totals.

**Change** to `scenario/METRICS.md`, following the review:

- **Declarative:** a management-approved, dated policy sits toward the top of the range; an unsupported vendor or personal claim toward the bottom. No sub-level was added.
- **Documented:** requires a named owner (person or role) and an approval or effective date; otherwise the evidence is `declarative`.
- **Observed:** must state its scope, as covered items out of in-scope items. A point-in-time state shows coverage, not operation.
- **Tested:** must cover at least one full cycle of the control, and "acted on" means anomalies reviewed and actions recorded and followed up. Logs kept but not reviewed are `observed`.
- **Contradiction rule clarified,** answering the reviewer's question: evidence showing a control failing never raises the level. The level falls to the strongest evidence that still supports the control, and the score falls within that cap. A generic example is given.
- **New `coverage` field** (`covered`, `in_scope`, `unit`), required for `observed` and `tested`, `null` otherwise. `analysis/check_submission.py` checks it. The questionnaire adds question 9b.

**Added measure,** computed by `analysis/analyze.py`: pairwise disagreements at the same level are split into those where the assessors counted a **different scope** (in-scope number or unit) and those with the same scope (judgement). The report lists, per metric, the scopes assessors counted.

**Unchanged:** the scenario, the evidence files, the eight metrics, the level caps, and the primary measures (ICC and kappa on scores).

### Amendment 4: human pilot (2026-12-15, before any data was collected)

**Reason.** The human pilot required by §2 was run by one person who will not take part (see `pilot/PILOT.md`). It took 300 minutes, not the estimated 2 to 3 hours, and showed places where the instructions, not the assessor's judgement, could cause disagreement.

**Changes:**

- **Time estimate:** 3 to 5 hours, and the task may be split over several sessions.
- **Retention rule (Part 2):** a connection or key gets the longest retention of any data it protects.
- **Algorithm names:** new `scenario/ALGORITHMS.md`, kept in sync with `iack-pqc` by a test.
- **Coverage unit per metric:** fixed in METRICS.md and checked by `check_submission.py`. This narrows Amendment 3: the unit is no longer the assessor's choice, while what counts as in scope still is. The analysis of scope disagreements is unchanged.
- **A-2:** defines a service connection, including connections to provider-run services.
- **E-09:** states where the settings came from.
- **Scoring anchors:** significant gaps in both coverage and operation belong at 0.25, not 0.5.
- **`assessment_date`:** set to the date the participant finishes.

**Unchanged:** the organisation, the other evidence files, the eight metrics, the level caps, the fixed values and the primary measures. The pilot's scores are not data and are not published.

## 9. References

- Shrout, P. E., & Fleiss, J. L. (1979). Intraclass correlations: uses in assessing rater reliability. *Psychological Bulletin*, 86(2), 420–428.
- Fleiss, J. L. (1971). Measuring nominal scale agreement among many raters. *Psychological Bulletin*, 76(5), 378–382.
- Koo, T. K., & Li, M. Y. (2016). A guideline of selecting and reporting intraclass correlation coefficients for reliability research. *Journal of Chiropractic Medicine*, 15(2), 155–163.
- Landis, J. R., & Koch, G. G. (1977). The measurement of observer agreement for categorical data. *Biometrics*, 33(1), 159–174.
