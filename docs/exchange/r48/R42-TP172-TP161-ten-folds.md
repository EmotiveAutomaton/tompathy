# R42-TP172-TP161-ten-folds · How sensitive is the need-tag increment to this registered setting?

**1. Question and prediction.** How sensitive is the need-tag increment to this registered setting? Change only ten writer-disjoint folds; retain the original writer roster, target ratings, head rotations and 200 donor shuffles.

**2. Source and size.** Class P. Crowd-enVENT recalled-event traits and appraisals. 2,379 writers and 27 ratings.

**3. Registered quantities.**

| Step | Mean gain | Lower 95% | Upper 95% | Band low | Band high | Outcomes above band | Passes / 200 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| channel_after_need | 0.008301683 | 0.005043068 | 0.01157551 | unavailable | unavailable | unavailable | 0 |
| channel_first | 0.02813143 | 0.02306374 | 0.03330309 | unavailable | unavailable | unavailable | 0 |
| need_after_all | 0.0282657 | 0.02278187 | 0.03356659 | 0.004113734 | 0.01809296 | 10 | 0 |
| need_first | 0.04809544 | 0.04147628 | 0.05478211 | 0.01603652 | 0.03252223 | 12 | 0 |

**4. Verdict.** **descriptive.** With ten writer-disjoint folds, the need-tag increment was 0.02827 (95% interval 0.02278 to 0.03357), above its rotation band and the original .010 margin, with 0/200 primary shuffle passes. This is an optional descriptive setting.

**5. Limit.** Optional settings do not replace the registered primary fit. Intervals resample whole writers; all 27 outcomes and each step’s controls are supplied. A null band is unavailable for steps that add no rotated need head. The registered writer-level comparison used ridge 1, five folds and feeling in the base.

**6. Withholding and release.** Individual records, texts, identities and fitted personal weights stay with the source. All available group statistics are reportable under DC.

**7. Tables and code.** [TP172-TP161-ten-folds.json](../../../docs/exchange/r42/block-09/results/TP172-TP161-ten-folds.json) · [w39_week42_blocks.py](../../../scripts/w39_week42_blocks.py) · [R42-TP161-writer.md](../../../docs/exchange/r48/R42-TP161-writer.md) · [TP172-TP161-ten-folds-steps.csv](../../../docs/exchange/r42/block-09/tables/TP172-TP161-ten-folds-steps.csv) · [TP172-TP161-ten-folds-scores.csv](../../../docs/exchange/r42/block-09/tables/TP172-TP161-ten-folds-scores.csv) · [TP172-TP161-ten-folds-groups.csv](../../../docs/exchange/r42/block-09/tables/TP172-TP161-ten-folds-groups.csv) · [Report builder](../../../scripts/r48_reports.py)
