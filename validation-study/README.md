# IACK validation study 1: participant instructions

Thank you for taking part. This study measures **how much independent assessors agree** when they score the same organisation with IACK. It is not a test of you. Disagreement is a finding about IACK, not a mistake by you.

The study design and analysis plan are fixed in [PROTOCOL.md](PROTOCOL.md) before any results are collected.

**Estimated time:** 3 to 5 hours. You can split it over several sessions. In the pilot, a participant without a security assessment background took 5 hours over several sessions, including time spent looking up security terms.

## Rules

1. **Work alone.** Do not discuss the scenario or your scores with anyone, other participants included, until the study closes. Questions go privately to the study coordinator. Answers that clarify the instructions are shared with all participants in [CLARIFICATIONS.md](CLARIFICATIONS.md): read it before you start and again before you submit.
2. **Use only the evidence provided.** If something is not shown in `scenario/evidence/`, treat it as not shown.
3. **Don't change the fixed values:** weights, thresholds, `systems_total` and `years_to_crqc`.

## Steps

1. **Install IACK** (Python 3.11 or later):

   ```bash
   pip install "iack-framework>=0.3.2"
   ```

2. **Read the scenario:** [scenario/ORGANIZATION.md](scenario/ORGANIZATION.md), then the scoring guide in [scenario/METRICS.md](scenario/METRICS.md), then the evidence in [scenario/evidence/](scenario/evidence/).

3. **Part 1: the eight metrics.** Copy `templates/assessment.json`, replace `PARTICIPANT_CODE` with the code you were given, and set `assessment_date` to the date you finish. For each metric:
   - set `score` (0 to 1);
   - list the evidence IDs you relied on in `evidence`, for example `["E-01", "E-02"]`;
   - set `evidence_level` to the strongest level that supports your score: `declarative`, `documented`, `observed` or `tested` (see "Evidence levels" in METRICS.md). The level caps the score;
   - for `observed` and `tested`, set `coverage` to what you counted, using the unit given for that metric in METRICS.md, for example `{"covered": 5, "in_scope": 9, "unit": "systems"}`. Otherwise leave it `null`.

   Then check your file:

   ```bash
   iack-validate assessment.json
   iack-score assessment.json
   ```

4. **Part 2: post-quantum inventory.** Copy `templates/pqc-inventory.json`, set `assessment_date` to the date you finish, and build the inventory from E-13 (algorithms) and E-14 (retention and migration estimates). [scenario/ALGORITHMS.md](scenario/ALGORITHMS.md) explains the algorithm names; you don't need a cryptography background.
   - Add **one asset per algorithm use** you identify. For example, a TLS connection usually has a key establishment asset and a signature asset.
   - A TLS 1.2 cipher suite name such as `ECDHE-RSA-AES128-GCM-SHA256` contains both: `ECDHE` is the key establishment and `RSA` is the signature. Record each **once**. If another line of output already shows the key establishment, for example `Server Temp Key: ECDH`, don't record it twice.
   - In `system`, use **only the 9 system names** listed in ORGANIZATION.md. Assign a component that is not a system itself, such as a certificate authority, to the system it serves.
   - For `key_establishment` and `encryption` assets, set `data_shelf_life_years` and `migration_time_years` from E-14, using your judgement where it does not say exactly.
   - **A connection carries all the data that passes through it.** Use the **longest** retention of any data that the connection or key protects. For example, a connection that carries both 1-year session data and 25-year records gets 25 years.
   - Record symmetric KMS keys by their real algorithm (`AES-256-GCM`). IACK rejects `SYMMETRIC_DEFAULT`.
   - Leave `systems_total` at 9 and `years_to_crqc` at 15.

   Then run:

   ```bash
   iack-pqc pqc-inventory.json --weight 0.1
   ```

   If IACK rejects something, fix it and run again. Then note in the questionnaire what was unclear.

5. **Check your submission:**

   ```bash
   python validation-study/analysis/check_submission.py assessment.json pqc-inventory.json
   ```

   It runs the IACK checks and the study checks: a valid `evidence_level` for every metric, `coverage` where the level needs it, scores within the cap for that level, the fixed values, and system names. Fix every **ERROR**. A **WARNING**, such as a score above the cap, may be deliberate. If so, explain it in the questionnaire.

6. **Questionnaire:** answer the questions in [QUESTIONNAIRE.md](QUESTIONNAIRE.md).

7. **Submit privately** to the study coordinator: your `assessment.json`, your `pqc-inventory.json`, your questionnaire answers, and the time you spent. Do not post them publicly.

## Privacy

Submissions are identified only by your participant code. Results are published as aggregates and anonymised individual scores. You may choose to be credited by name, or to stay anonymous, and you can withdraw your data until the analysis is published.
