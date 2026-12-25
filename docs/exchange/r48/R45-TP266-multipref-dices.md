# R45-TP266-multipref-dices · Do the 38 frozen scores help forecast when MultiPref evaluators disagree?

**1. Question and registration.** Do the 38 frozen scores help forecast when MultiPref evaluators disagree? Check whether reply scores add information beyond simple text features.

**2. Sample and exclusions.** MultiPref, released training comparisons, DC-20261223-R47 A2. Use the same approved projection as the [static counts](R45-TP266-multipref.md). Model inputs are the two replies. Rating codes retain every distinct choice, including ties. Of 10,461 comparisons, 10,461 have usable held pairs. 227 distinct raters, 31,204 within-half pairs and 14,402 usable comparison halves across 5,288 connected prompt and answer groups. Require two distinct unambiguous raters in the held half. Omit unusable halves. Each retained half gets one vote.

**3. Calibration.** All 38 scores varied. Verified order invariance, transitive groups, exclusion of same-rater pairs, flat forecasts, 200 planted cases and 1166 durable batches. Five prompt-group folds crossed with two rater halves. Train on other groups and the opposite half only. Use 2,000 crossed group and rater draws with forecasts fixed.

**4. Result.** **Description.** Mean disagreement was 65.54% across the retained halves. The 38 scores changed held performance by -0.0051454 nats. Positive values favor the added scores.

| Features | Loss in nats | Gain in nats | 95% low | 95% high |
| --- | --- | --- | --- | --- |
| Simple | 0.6427569 | — | — | — |
| Simple plus 38 | 0.6479023 | -0.0051454 | -0.0075065 | -0.0019225 |

**5. Competing explanations.** Compare length, word counts and punctuation against those measures plus score means and absolute differences across replies. The same 128-token input limit as the DICES and four-answer checks can omit endings. These tests have different tasks and rater coverage.

**6. Engine decision.** Complete the third transfer check. Keep the three studies separate and preserve all five protected decisions.

**7. Scope.** The comparison can measure disagreement among raters. It cannot tell us which label is right or why any individual chose it. Fixed-forecast intervals omit fitting uncertainty.

[TP266-multipref-dices.json](../../../docs/exchange/r45/dec23a/results/TP266-multipref-dices.json) · [REGISTRATION.md](../../../docs/exchange/r45/dec23a/REGISTRATION.md) · [GPT_PREFLIGHT_REVIEW.md](../../../docs/exchange/r45/dec23a/GPT_PREFLIGHT_REVIEW.md) · [DEC25_SUPPLEMENT.md](../../../docs/exchange/r45/dec23a/DEC25_SUPPLEMENT.md) · [r45_tp266_multipref_dices.py](../../../scripts/r45_tp266_multipref_dices.py) · [r45_tp258_ext_dices.py](../../../scripts/r45_tp258_ext_dices.py) · [r45_tp266_multipref.py](../../../scripts/r45_tp266_multipref.py) · [r45_tp251.py](../../../scripts/r45_tp251.py) · [Report builder](../../../scripts/r48_reports.py)
