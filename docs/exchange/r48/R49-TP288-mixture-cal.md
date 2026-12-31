# R49-TP288-mixture-cal · Can held-item choices distinguish an opposed minority from random clicks?

**1. Question and registration.** Can held-item choices distinguish an opposed minority from random clicks? At most six false splits in 200 and 35 in 1,000, with at least 190 initial recoveries.

**2. Sample and exclusions.** Synthetic panels of 200 raters, including 40 random voters and three response habits. Each paired alternative adds ten consistently opposed voters. The 1,000 panels include the first 200.

**3. Calibration.** Hold out two items per dimension in each of four folds. Fit the alarm, scale and opposing group on the remaining votes. Require gains in every fold.

**4. Result.** **Calibration failed.** The estimator recovered 200 initial plants but split 46 null panels. The larger bank had 210 false splits.

| Panels | False splits | Allowance | Recovered |
| --- | --- | --- | --- |
| 200 | 46 | 6 | 200 |
| 1000 | 210 | 35 | 999 |

**5. Competing explanations.** Random responses can occasionally form an apparently opposing group even under item holdout.

**6. Engine decision.** Withhold the human voting arm and its dependent generative rooms. Continue clarification independently.

**7. Scope.** A method failure cannot identify whether real people form preference groups.

[TP288-mixture-cal.json](../../../docs/exchange/r49/dec30a/results/TP288-mixture-cal.json) · [REGISTRATION.md](../../../docs/exchange/r49/dec30a/REGISTRATION.md) · [GPT_PREFLIGHT_REVIEW.md](../../../docs/exchange/r49/dec30a/GPT_PREFLIGHT_REVIEW.md) · [Report builder](../../../scripts/r48_reports.py)
