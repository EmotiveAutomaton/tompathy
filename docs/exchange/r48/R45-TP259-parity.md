# R45-TP259-parity · Can independent acoustic implementations reproduce each other?

**1. Question and registration.** Can independent acoustic implementations reproduce each other? Two implementations of the same estimator should agree.

**2. Sample and exclusions.** Synthetic 512-sample frames at 16 kHz. Half int16 and half float32. 200 independent constructed fixtures. No human contributors, so no minimum contributor cell applies.

**3. Calibration.** Every absolute discrepancy over 1e-10 is flagged. Each 95% flag interval resamples the 200 binary fixture results with replacement 2,000 times.

**4. Result.** **Calibration.** Within-method differences stayed below 2.3e-14. Burg and Yule-Walker differed in 200 of 200 fixtures.

| Comparison | Max difference | Flags /200 | Flag rate 95% |
| --- | --- | --- | --- |
| autocorrelation | 6.661338e-16 | 0 | [0.000, 0.000] |
| Yule-Walker | 2.29209e-14 | 0 | [0.000, 0.000] |
| Burg | 2.220446e-16 | 0 | [0.000, 0.000] |
| Burg vs Yule-Walker | 4.521726e-07 | 200 | [1.000, 1.000] |

**5. Competing explanations.** FFT versus direct lag products, closed solve versus Levinson, error recurrence versus FIR reconstruction. The two estimators use different finite-window criteria.

**6. Engine decision.** Flag the cross-method discrepancy, maximum 4.52e-7, and keep estimators distinct. The 157/200 human-study eligibility screen stays failed.

**7. Scope.** The calculation checks neither recorded speaker state nor the predictive accuracy of voice cues.

[TP259-parity.json](../../../docs/exchange/r45/dec23a/results/TP259-parity.json) · [REGISTRATION.md](../../../docs/exchange/r45/dec23a/REGISTRATION.md) · [GPT_PREFLIGHT_REVIEW.md](../../../docs/exchange/r45/dec23a/GPT_PREFLIGHT_REVIEW.md) · [Report builder](../../../scripts/r48_reports.py)
