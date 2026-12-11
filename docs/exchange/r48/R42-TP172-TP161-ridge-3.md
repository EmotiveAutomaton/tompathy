# R42-TP172-TP161-ridge-3 · How sensitive is the need-tag increment to this registered setting?

**1. Question and prediction.** How sensitive is the need-tag increment to this registered setting? Change only ridge penalty 3; retain the original writer roster, target ratings, head rotations and 200 donor shuffles.

**2. Source and size.** Class P. Crowd-enVENT recalled-event traits and appraisals. 2,379 writers and 27 ratings.

**3. Registered quantities.**

| Step | Mean gain | Lower 95% | Upper 95% | Band low | Band high | Outcomes above band | Passes / 200 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| channel_after_need | 0.008703172 | 0.005431613 | 0.01199091 | unavailable | unavailable | unavailable | 0 |
| channel_first | 0.02581781 | 0.02069604 | 0.03075451 | unavailable | unavailable | unavailable | 0 |
| need_after_all | 0.02871583 | 0.02331542 | 0.03395519 | 0.003669965 | 0.01731519 | 12 | 0 |
| need_first | 0.04583047 | 0.03934563 | 0.05226339 | 0.01223914 | 0.03025984 | 14 | 0 |

**4. Verdict.** **descriptive.** With ridge penalty 3, the need-tag increment was 0.02872 (95% interval 0.02332 to 0.03396), above its rotation band and the original .010 margin, with 0/200 primary shuffle passes. This is an optional descriptive setting.

**5. Limit.** Optional settings do not replace the registered primary fit. Intervals resample whole writers; all 27 outcomes and each step’s controls are supplied. A null band is unavailable for steps that add no rotated need head. The registered writer-level comparison used ridge 1, five folds and feeling in the base.

**6. Withholding and release.** Individual records, texts, identities and fitted personal weights stay with the source. All available group statistics are reportable under DC.

**7. Tables and code.** [TP172-TP161-ridge-3.json](../../../docs/exchange/r42/block-09/results/TP172-TP161-ridge-3.json) · [w39_week42_blocks.py](../../../scripts/w39_week42_blocks.py) · [R42-TP161-writer.md](../../../docs/exchange/r48/R42-TP161-writer.md) · [TP172-TP161-ridge-3-steps.csv](../../../docs/exchange/r42/block-09/tables/TP172-TP161-ridge-3-steps.csv) · [TP172-TP161-ridge-3-scores.csv](../../../docs/exchange/r42/block-09/tables/TP172-TP161-ridge-3-scores.csv) · [TP172-TP161-ridge-3-groups.csv](../../../docs/exchange/r42/block-09/tables/TP172-TP161-ridge-3-groups.csv) · [Report builder](../../../scripts/r48_reports.py)
