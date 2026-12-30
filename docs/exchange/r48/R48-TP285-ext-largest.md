# R48-TP285-ext-largest · Does omitting the largest Community group change the reaction result?

**1. Question and registration.** Does omitting the largest Community group change the reaction result? Recompute both contrasts on fixed predictions without the largest group by original menu count.

**2. Sample and exclusions.** The component-capped Community Alignment test on Spark. 19,110 matched observations across 135 groups before omission. Remove 5,565 matched observations from one group.

**3. Calibration.** Reconstruct each loss, donor and interval before removing the group. Keep fitted models and donor assignments fixed. Resample 2,000 times with equal group weight.

**4. Result.** **Description.** Both intervals still include zero. The estimated gain against opening alone changed from −0.02144 to −0.02141 nats.

| Sample | Menus | Groups | Gain vs solo [95% interval] | Gain vs stranger [95% interval] |
| --- | --- | --- | --- | --- |
| primaryReplay | 19110 | 135 | -0.021442 [-0.052405, +0.009212] | +0.050931 [-0.012347, +0.137847] |
| sensitivity | 13545 | 134 | -0.021411 [-0.051470, +0.010791] | +0.051216 [-0.014439, +0.140635] |

**5. Competing explanations.** The group includes many rows but received only one of 135 equal weights.

**6. Engine decision.** The largest evaluation group alone does not explain the result.

**7. Scope.** This check leaves its original training influence in place.

[TP285-ext-largest.json](../../../docs/exchange/r48/dec29a/results/TP285-ext-largest.json) · [REGISTRATION.md](../../../docs/exchange/r48/dec29a/REGISTRATION.md) · [GPT_PREFLIGHT_REVIEW.md](../../../docs/exchange/r48/dec29a/GPT_PREFLIGHT_REVIEW.md) · [Report builder](../../../scripts/r48_reports.py)
