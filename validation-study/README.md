# IACK validation study 1: participant instructions

Thank you for taking part. This study measures **how much independent assessors agree** when they score the same organisation with IACK. It is not a test of you. Disagreement is a finding about IACK, not a mistake by you.

The study design and analysis plan are fixed in [PROTOCOL.md](PROTOCOL.md) before any results are collected.

**Estimated time:** 2 to 3 hours. The pilot run will confirm this.

## Rules

1. **Work alone.** Do not discuss the scenario or your scores with anyone, other participants included, until the study closes. Questions go privately to the study coordinator. Answers that clarify the instructions are shared with all participants.
2. **Use only the evidence provided.** If something is not shown in `scenario/evidence/`, treat it as not shown.
3. **Don't change the fixed values:** weights, thresholds, `systems_total` and `years_to_crqc`.

## Steps

1. **Install IACK** (Python 3.11 or later):

   ```bash
   pip install "iack-framework>=0.3.2"
   ```

2. **Read the scenario:** [scenario/ORGANIZATION.md](scenario/ORGANIZATION.md), then the scoring guide in [scenario/METRICS.md](scenario/METRICS.md), then the evidence in [scenario/evidence/](scenario/evidence/).

3. **Part 1: the eight metrics.** Copy `templates/assessment.json` and replace `PARTICIPANT_CODE` with the code you were given. For each metric:
   - set `score` (0 to 1);
   - list the evidence IDs you relied on in `evidence`, for example `["E-01", "E-02"]`;
   - set `evidence_level` to the strongest level that supports your score: `declarative`, `documented`, `observed` or `tested` (see "Evidence levels" in METRICS.md). The level caps the score.

   Then check your file:

   ```bash
   iack-validate assessment.json
   iack-score assessment.json
   ```

4. **Part 2: post-quantum inventory.** Copy `templates/pqc-inventory.json` and build the inventory from E-13 (algorithms) and E-14 (retention and migration estimates):
   - Add **one asset per algorithm use** you identify. For example, a TLS connection usually has a key establishment asset and a signature asset.
   - For `key_establishment` and `encryption` assets, set `data_shelf_life_years` and `migration_time_years` from E-14, using your judgement where it does not say exactly.
   - Record symmetric KMS keys by their real algorithm (`AES-256-GCM`). IACK rejects `SYMMETRIC_DEFAULT`.
   - Leave `systems_total` at 9 and `years_to_crqc` at 15.

   Then run:

   ```bash
   iack-pqc pqc-inventory.json --weight 0.1
   ```

   If IACK rejects something, fix it and run again. Then note in the questionnaire what was unclear.

5. **Questionnaire:** answer the questions in [QUESTIONNAIRE.md](QUESTIONNAIRE.md).

6. **Submit privately** to the study coordinator: your `assessment.json`, your `pqc-inventory.json`, your questionnaire answers, and the time you spent. Do not post them publicly.

## Privacy

Submissions are identified only by your participant code. Results are published as aggregates and anonymised individual scores. You may choose to be credited by name, or to stay anonymous, and you can withdraw your data until the analysis is published.
