# R42-TP160-stories · Do recalled stories readings beat length and pleasantness on outside ratings?

**1. Question and prediction.** Do recalled stories readings beat length and pleasantness on outside ratings? Preserve the parent’s held-out forecasts and folds. Apply the supplied word, length replay and null-world guards. A kept word requires a positive corrected interval.

**2. Source and size.** Class P. Recalled stories. 2,589 eligible writers, 2,629 stories, one outside score (Openness).

**3. Registered quantities.**

| Quantity | Mean | Lower 95% | Upper 95% | Passes / 200 shuffles |
| --- | --- | --- | --- | --- |
| lead | 0.03832957 | -0.01571167 | 0.07742398 | 0 |
| lead_corrected | 0.03821914 | -0.01605906 | 0.07736145 | 0 |
| adds | 0.02449522 | -0.01180731 | 0.05316418 | 2 |

**4. Verdict.** **undecided.** The corrected mean lead was 0.03822 (95% interval -0.01606 to 0.07736). The uncorrected lead was 0.03833 (95% interval -0.01571 to 0.07742). The lead and corrected-lead controls passed on 0/200 and 0/200 shuffles. Source margins from TP160-cal-stories were 0.068522 and 0.065610. The length-only replay lead was 0.04788 (95% interval 0.00536 to 0.08285). At the registered margin its verdict was undecided (interval not clear of 0 or of m). With squared features and their product, the lead was 0.03009 (95% interval -0.02229 to 0.07171). The corrected interval includes zero and the calibrated corrected size. This source contributes an undecided word to the five-source table.

**5. Limit.** Writer intervals use 2,000 whole-person resamples of fixed forecasts. The correction assumes independent reader errors. Negative skills enter paired leads at zero; the replay table shows where earlier estimates used negative skills. The earlier length or plain-feature comparison is printed beside the replay for every panel and outcome.

**6. Withholding and release.** Individual records, texts, identities and fitted personal weights stay with the source. All available group statistics are reportable under DC.

**7. Tables and code.** [TP160-stories.json](../../../docs/exchange/r42/block-06/results/TP160-stories.json) · [w39_week42_lead.py](../../../scripts/w39_week42_lead.py) · [w39_week42_forecasts.py](../../../scripts/w39_week42_forecasts.py) · [TP160-stories-panels.csv](../../../docs/exchange/r42/block-06/tables/TP160-stories-panels.csv) · [TP160-stories-scores.csv](../../../docs/exchange/r42/block-06/tables/TP160-stories-scores.csv) · [TP160-stories-replay.csv](../../../docs/exchange/r42/block-06/tables/TP160-stories-replay.csv) · [TP160-stories-calibration.csv](../../../docs/exchange/r42/block-06/tables/TP160-stories-calibration.csv) · [Report builder](../../../scripts/r48_reports.py)
