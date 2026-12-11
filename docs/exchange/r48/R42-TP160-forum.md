# R42-TP160-forum · Do forum topics and needs beat length and pleasantness in predicting award share?

**1. Question and prediction.** Do forum topics and needs beat length and pleasantness in predicting award share? Use the original held-out forecasts and author folds. Compare their mean lead, corrected lead, and increment against the fixed plain features.

**2. Source and size.** Class P. Public direct forum replies. 26,282 replies from 1,854 authors; one award-share outcome per author.

**3. Registered quantities.**

| Quantity | Mean | Lower 95% | Upper 95% | Passes / 200 shuffles |
| --- | --- | --- | --- | --- |
| lead | -0.347777 | -0.3994737 | -0.2942424 | 0 |
| lead_corrected | -0.3488634 | -0.3999863 | -0.2962196 | 0 |
| adds | 0.001223437 | -0.003171133 | 0.005781253 | 0 |

**4. Verdict.** **gone.** Corrected lead -0.34886 (95% interval -0.39999 to -0.29622); increment from adding the readings 0.00122 (95% interval -0.00317 to 0.00578). The source is gone by trails: the entire lead interval favors plain features. The length-only replay was -0.34686 (95% interval -0.39933 to -0.29389); the nonlinear lead was -0.34699 (95% interval -0.39842 to -0.29333).

**5. Limit.** Intervals use 2,000 whole-author resamples with fixed forecasts. Forum awards depend on the threads authors join. These results do not establish which words caused a vote. The length replay preserves the prior primary point estimate. Other panel replays and the effect of flooring negative skills are in the side table.

**6. Withholding and release.** Individual records, texts, identities and fitted personal weights stay with the source. All available group statistics are reportable under DC.

**7. Tables and code.** [TP160-forum.json](../../../docs/exchange/r42/block-12/results/TP160-forum.json) · [w39_week42_forecasts.py](../../../scripts/w39_week42_forecasts.py) · [w39_week42_lead.py](../../../scripts/w39_week42_lead.py) · [TP160-forum-panels.csv](../../../docs/exchange/r42/block-12/tables/TP160-forum-panels.csv) · [TP160-forum-scores.csv](../../../docs/exchange/r42/block-12/tables/TP160-forum-scores.csv) · [TP160-forum-replay.csv](../../../docs/exchange/r42/block-12/tables/TP160-forum-replay.csv) · [TP160-forum-calibration.csv](../../../docs/exchange/r42/block-12/tables/TP160-forum-calibration.csv) · [Report builder](../../../scripts/r48_reports.py)
