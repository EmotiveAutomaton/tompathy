# R41-TP146-gate · Which answer marks agreed across readers on the same battles?

**1. Question and prediction.** Which answer marks agreed across readers on the same battles? Each of praise, agreement and handover needs nominal kappa of at least .60 on paired responses to continue.

**2. Source and size.** Class P. LMArena Arena Human Preference 55K, Apache 2.0. 300 original battles with 600 responses. Prompt marks have 300 opportunities.

**3. Registered quantities.**

| Field | Paired | B missing | W missing | Both missing | Kappa | Disposition |
| --- | --- | --- | --- | --- | --- | --- |
| agree | 524 | 76 | 76 | 76 | 0.1890747 | dropped |
| handover | 524 | 76 | 76 | 76 | 0.2672605 | dropped |
| praise | 524 | 76 | 76 | 76 | 0.4908384 | dropped |
| states_view | 293 | 7 | 7 | 7 | 0.2373102 | descriptive |
| wants_to_learn | 293 | 7 | 7 | 7 | 0.6169749 | descriptive |
| warm | 524 | 76 | 76 | 76 | 0.6827254 | descriptive |

**4. Verdict.** **all three fields dropped.** praise 0.4908; agree 0.1891; handover 0.2673.

**5. Limit.** Nominal kappa uses paired complete answers on the original categories. Prompt fields and warmth are descriptive. Agreement alone does not establish an association with voting. Chiang et al. (2024), Chatbot Arena. The two-reader agreement threshold was registered in advance.

**6. Withholding and release.** Individual records, texts, identities and fitted personal weights stay with the source. All available group statistics are reportable under DC.

**7. Tables and code.** [TP146-gate.json](../../../docs/exchange/r41/block-32/results/TP146-gate.json) · [w39_week41_battles.py](../../../scripts/w39_week41_battles.py) · [Report builder](../../../scripts/r48_reports.py)
