# R45-TP266-dices · How often do two raters assign different categorical values to the same item?

**1. Question and registration.** How often do two raters assign different categorical values to the same item? Multiple ratings can identify disagreement that a mean score conceals.

**2. Sample and exclusions.** DICES-350 and Community Alignment, CC BY 4.0. Static whole-conversation rating or identical first-turn menu. All reported cells have at least eleven distinct raters. Repeated identical ratings within an item collapse. Conflicting repeated ratings are excluded.

**3. Calibration.** Exact unequal ordered-pair fraction by item, averaged with equal item weights and 2,000 whole-item draws. No trained model, null or plant.

**4. Result.** **Description.** The DICES rating rarely differs. Community Alignment first-turn choices differ much more often.

| Panel | Shared items | Raters | Different | 95% range |
| --- | --- | --- | --- | --- |
| dices | 350 | 123 | +0.019889 | +0.016882 to +0.023350 |
| community | 2928 | 2877 | +0.553237 | +0.545596 to +0.560762 |

**5. Competing explanations.** The number and meaning of choices differ. The two rates are descriptive and should not be subtracted. A menu requires the same prompt and four responses in the same order.

**6. Engine decision.** Keep static comparisons only. A predictor using the full 38 coordinates requires a separate fit.

**7. Scope.** Whole-item intervals condition on the observed rater pool.

[TP266-dices.json](../../../docs/exchange/r45/dec23a/results/TP266-dices.json) · [REGISTRATION.md](../../../docs/exchange/r45/dec23a/REGISTRATION.md) · [GPT_PREFLIGHT_REVIEW.md](../../../docs/exchange/r45/dec23a/GPT_PREFLIGHT_REVIEW.md) · [Report builder](../../../scripts/r48_reports.py)
