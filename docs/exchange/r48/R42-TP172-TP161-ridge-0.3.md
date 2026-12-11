# R42-TP172-TP161-ridge-0.3 · How sensitive is the need-tag increment to this registered setting?

**1. Question and prediction.** How sensitive is the need-tag increment to this registered setting? Change only ridge penalty 0.3; retain the original writer roster, target ratings, head rotations and 200 donor shuffles.

**2. Source and size.** Class P. Crowd-enVENT recalled-event traits and appraisals. 2,379 writers and 27 ratings.

**3. Registered quantities.**

| Step | Mean gain | Lower 95% | Upper 95% | Band low | Band high | Outcomes above band | Passes / 200 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| channel_after_need | 0.008605119 | 0.005321616 | 0.01186073 | unavailable | unavailable | unavailable | 0 |
| channel_first | 0.02571786 | 0.02058764 | 0.03063161 | unavailable | unavailable | unavailable | 0 |
| need_after_all | 0.02835182 | 0.02292156 | 0.03362114 | 0.003452364 | 0.01710224 | 11 | 0 |
| need_first | 0.04546456 | 0.03896281 | 0.05204323 | 0.01205146 | 0.03010352 | 14 | 0 |

**4. Verdict.** **descriptive.** With ridge penalty 0.3, the need-tag increment was 0.02835 (95% interval 0.02292 to 0.03362), above its rotation band and the original .010 margin, with 0/200 primary shuffle passes. This is an optional descriptive setting.

**5. Limit.** Optional settings do not replace the registered primary fit. Intervals resample whole writers; all 27 outcomes and each step’s controls are supplied. A null band is unavailable for steps that add no rotated need head. The registered writer-level comparison used ridge 1, five folds and feeling in the base.

**6. Withholding and release.** Individual records, texts, identities and fitted personal weights stay with the source. All available group statistics are reportable under DC.

**7. Tables and code.** [TP172-TP161-ridge-0.3.json](../../../docs/exchange/r42/block-09/results/TP172-TP161-ridge-0.3.json) · [w39_week42_blocks.py](../../../scripts/w39_week42_blocks.py) · [R42-TP161-writer.md](../../../docs/exchange/r48/R42-TP161-writer.md) · [TP172-TP161-ridge-0.3-steps.csv](../../../docs/exchange/r42/block-09/tables/TP172-TP161-ridge-0.3-steps.csv) · [TP172-TP161-ridge-0.3-scores.csv](../../../docs/exchange/r42/block-09/tables/TP172-TP161-ridge-0.3-scores.csv) · [TP172-TP161-ridge-0.3-groups.csv](../../../docs/exchange/r42/block-09/tables/TP172-TP161-ridge-0.3-groups.csv) · [Report builder](../../../scripts/r48_reports.py)
