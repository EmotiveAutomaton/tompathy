# R45-TP266-multipref · How often do two raters choose different preference labels?

**1. Question and registration.** How often do two raters choose different preference labels? Quantify disagreement before fitting a model.

**2. Sample and exclusions.** MultiPref, released training comparisons, DC-20261223-R47 A2. 10,461 comparisons, 227 evaluators. Within each comparison count distinct pairs with a single recorded choice each. Average over comparisons with 2,000 comparison resamples.

**3. Calibration.** Descriptive only. No test of the full feature model.

**4. Result.** **Description.** Raters gave different labels on 66.0% of within-comparison pairs on average.

| Annotation subset | Comparisons | Raters | Disagree | 95% low | 95% high |
| --- | --- | --- | --- | --- | --- |
| all | 10461 | 227 | 0.6604212 | 0.6558324 | 0.6652009 |
| checked | 9222 | 227 | 0.6322381 | 0.6252968 | 0.63916 |
| unchecked | 2968 | 223 | 0.08833109 | 0.07934636 | 0.09799107 |

**5. Competing explanations.** Checked means at least one helpfulness, harmlessness or truthfulness reason field was populated. Subsets overlap at comparison level and mix expert and general raters.

**6. Engine decision.** Preserve all five sufficiently supported categories. No preference predictor has qualified.

**7. Scope.** Reason availability depends on the form and answer. Differences across subsets do not estimate an effect of asking for reasons. Intervals condition on the raters.

[TP266-multipref.json](../../../docs/exchange/r45/dec23a/results/TP266-multipref.json) · [REGISTRATION.md](../../../docs/exchange/r45/dec23a/REGISTRATION.md) · [GPT_PREFLIGHT_REVIEW.md](../../../docs/exchange/r45/dec23a/GPT_PREFLIGHT_REVIEW.md) · [Report builder](../../../scripts/r48_reports.py)
