# R42-TP160-events · Do Crowd-enVENT recalled events readings beat length and pleasantness on outside ratings?

**1. Question and prediction.** Do Crowd-enVENT recalled events readings beat length and pleasantness on outside ratings? Preserve the parent’s held-out forecasts and folds. Apply the supplied word, length replay and null-world guards. A kept word requires a positive corrected interval.

**2. Source and size.** Class P. Crowd-envent recalled events. 2,379 writers and 6,600 events with 27 trait and appraisal ratings.

**3. Registered quantities.**

| Quantity | Mean | Lower 95% | Upper 95% | Passes / 200 shuffles |
| --- | --- | --- | --- | --- |
| lead | 0.02267192 | 0.008740804 | 0.03628306 | 0 |
| lead_corrected | 0.01554276 | 0.001322304 | 0.02936541 | 0 |
| adds | 0.08653071 | 0.07777481 | 0.09460948 | 0 |

**4. Verdict.** **kept.** The corrected mean lead was 0.01554 (95% interval 0.00132 to 0.02937). The uncorrected lead was 0.02267 (95% interval 0.00874 to 0.03628). The lead and corrected-lead controls passed on 0/200 and 0/200 shuffles. Source margins from TP163-cal were 0.063586 and 0.054641. The length-only replay lead was 0.21734 (95% interval 0.20175 to 0.22874). At the registered margin its verdict was met (interval above 0 and estimate at least m). With squared features and their product, the lead was 0.01335 (95% interval -0.00088 to 0.02774). The positive corrected lead supports a small difference. Its upper interval bound is below the calibrated size. The nonlinear comparison no longer clears zero. This historical source is outside the five-source claim.

**5. Limit.** Writer intervals use 2,000 whole-person resamples of fixed forecasts. The correction assumes independent reader errors. Negative skills enter paired leads at zero; the replay table shows where earlier estimates used negative skills. The earlier length or plain-feature comparison is printed beside the replay for every panel and outcome.

**6. Withholding and release.** Individual records, texts, identities and fitted personal weights stay with the source. All available group statistics are reportable under DC.

**7. Tables and code.** [TP160-events.json](../../../docs/exchange/r42/block-06/results/TP160-events.json) · [w39_week42_lead.py](../../../scripts/w39_week42_lead.py) · [w39_week42_forecasts.py](../../../scripts/w39_week42_forecasts.py) · [TP160-events-panels.csv](../../../docs/exchange/r42/block-06/tables/TP160-events-panels.csv) · [TP160-events-scores.csv](../../../docs/exchange/r42/block-06/tables/TP160-events-scores.csv) · [TP160-events-replay.csv](../../../docs/exchange/r42/block-06/tables/TP160-events-replay.csv) · [TP160-events-calibration.csv](../../../docs/exchange/r42/block-06/tables/TP160-events-calibration.csv) · [Report builder](../../../scripts/r48_reports.py)
