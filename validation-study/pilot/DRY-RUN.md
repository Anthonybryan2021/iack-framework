# Dry run of validation study 1 (2026-12-06)

## What this was, and what it was not

The full participant task was run once by **Claude** (Anthropic's AI assistant), which also helped design the scenario. It followed only the participant instructions:

- installed the package in a clean environment;
- filled in both templates;
- ran `iack-validate`, `iack-score` and `iack-pqc`.

The goal was to find broken steps and unclear instructions before a person spends 2 to 3 hours on the task.

**This dry run does not measure how long the task takes, and its scores are not data.** An AI reads far faster than a person. Because it helped write the scenario, it also knows what each evidence file was meant to show. The human pilot required by the protocol (§2) is still needed to confirm the time estimate. Neither the dry run nor the pilot is included in the results.

## Reading load

| Material | Words |
|---|---|
| README (instructions) | 432 |
| ORGANIZATION | 321 |
| METRICS (scoring guide and evidence levels) | 655 |
| Evidence files E-01 to E-14 | 1,668 |
| QUESTIONNAIRE | 267 |
| Post-quantum guide (optional reference) | 798 |
| **Total** | **about 4,100** |

At a careful technical reading pace of 150 to 200 words per minute, reading alone takes roughly **20 to 30 minutes**. Scoring 8 metrics, building an inventory of about 14 assets and answering the questionnaire come on top. The 2 to 3 hour estimate is plausible, but **unconfirmed**.

> **Update (2026-12-15):** the human pilot took **300 minutes**, 95 of them reading. This estimate was far too low; see [PILOT.md](PILOT.md).

## Findings

| # | Finding | Effect | Change |
|---|---|---|---|
| 1 | Nothing restricts `system` names. Recording the internal CA (E-13) as its own system made IACK count it as an in-scope system. | **Inventory coverage inflated** from 7 to 8 of 9 | README: use only the 9 names. The check script reports unknown names. |
| 2 | `iack-validate` does not check `evidence_level`, which is a study field. | A participant could submit without levels, and the evidence-level measures would quietly lose data. | New `analysis/check_submission.py` |
| 3 | FIM coverage: E-01 marks three systems "n/a, provider-managed". It is unclear whether they count. | Different denominators, such as 5 of 6 or 5 of 9 | METRICS: provider-run systems are in scope; "n/a" is a gap in the evidence |
| 4 | E-09: "Vendor SOC 2 report states encryption at rest". The evidence levels do not say how to treat third-party statements. | Different evidence levels for C-1 | METRICS: a claim without the report's scope, period and result is `declarative` |
| 5 | The PACS TLS 1.2 cipher suite `ECDHE-RSA-…` contains a key exchange and a signature, and the key exchange also appears as `Server Temp Key: ECDH`. | Assets counted twice, changing the post-quantum metrics | README: record each once |

## What worked

- **Error messages are clear.** Messages from `iack-validate`, which since #60 show the value received, and from `iack-pqc` ("algorithm not recognised: 'SYMMETRIC_DEFAULT'") made every problem easy to fix.
- **Algorithm names:** every name in E-13 is classified correctly.
- **The table output** (`--format table`, #62) makes the post-quantum result readable at a glance.
