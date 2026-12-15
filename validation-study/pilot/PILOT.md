# Human pilot of validation study 1 (2026-12-15)

## What this was

One person who will **not** take part in the study did the whole participant task once, following only the participant instructions. The protocol requires this pilot (§2) to check the time estimate and find unclear instructions before data collection.

**Pilot participant:** Gianna Freking (credited by name with her permission). Background: B.S. in Computer Engineering and B.S. in Computer Science; cloud service engineer working on Salesforce development and API integrations. No security assessment, audit, GRC or cryptography experience, and has not used NIST CSF.

**The pilot's scores are not data.** They are not included in the results and are not published, so that they cannot influence participants. This file records only what the pilot showed about the task and the instructions.

## Time

| Part | Minutes |
|---|---|
| Setup (installing Python and IACK) | 5 |
| Reading the scenario and METRICS.md | 35 |
| Reading the 14 evidence files | 60 |
| Part 1: scoring the 8 metrics | 90 |
| Part 2: post-quantum inventory | 95 |
| Questionnaire | 15 |
| **Total** | **300** |

The work was split over several sessions, and included time spent looking up security terms. The 2 to 3 hour estimate was too low, and the AI dry run's reading estimate (20 to 30 minutes) was far below the 95 minutes a person needed. Participants are expected to have security assessment experience, so they may be faster, but that is not confirmed. **The estimate is now 3 to 5 hours**, and the instructions say the task can be split over several sessions.

## Findings and changes

All changes are recorded in PROTOCOL.md §8, Amendment 4, and were made before any participant started.

| # | Finding | Change |
|---|---|---|
| 1 | The task took 5 hours, not 2 to 3. | Estimate changed to 3 to 5 hours, sessions allowed. |
| 2 | The retention of patient-portal data could be read two ways: E-14 gives 1 year for session and messaging data, but patients also read results (clinical records) on the portal. The choice changes the post-quantum exposure metric. | README rule: a connection or key gets the **longest** retention of any data it protects. |
| 3 | Without a cryptography background, the materials did not explain which algorithm names are quantum-vulnerable. | New `scenario/ALGORITHMS.md`: what each name in the evidence means and how `iack-pqc` classifies it. A test keeps it in sync with the classifier. It also tells participants not to record a bare curve name such as `prime256v1`, which IACK 0.3.2 does not recognise. |
| 4 | The coverage unit was unclear for three metrics (I-2: systems or changes; K-1: keys or keys and certificates; A-2: whether a connection to a provider-run service counts). Different units would show up as scope disagreement that comes from the instructions, not from judgement. | METRICS.md now gives one coverage unit per metric, and `check_submission.py` checks it. What is in scope stays the assessor's judgement. A-2 defines a service connection, including connections to provider-run services. |
| 5 | E-09 did not say where the settings came from, so its evidence level was unclear. | E-09 now says it was exported from the cloud console and the endpoint management tool, and that the imaging-pacs and hr-app rows are vendor statements. |
| 6 | The scoring anchors left a gap when a control has significant gaps in **both** coverage and operation. | The 0.25 anchor now includes that case; 0.5 is for significant gaps in coverage **or** operation. |
| 7 | `assessment_date` was left at the template value. | The instructions say to set it to the date you finish. |

What worked: the participant check (`check_submission.py`) ran without problems; the `coverage` field from Amendment 3 was used for every metric; the evidence levels were described as mostly easy to apply; `iack-pqc` rejected nothing.

## Feedback on IACK itself

These points are about the framework, not the study instructions, so the study does not change because of them:

- Part 2 was the most useful for deciding what to fix first: shelf life plus migration time turns the quantum threat into concrete deadlines. For example, a long vendor replacement can be what makes an asset exposed.
- Part 1 mostly **records** problems the organisation already knew about (unreviewed alerts, accounts awaiting removal) rather than revealing new ones. It does document them in a form that can be shown to others.
- With equal weights, and all eight metrics below threshold, the scores alone do not show which gap matters most.
