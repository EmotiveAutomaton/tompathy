# R44-TP249-oracle · Does the innovation filter leave the planted state easy to forecast?

**1. Question and registration.** Does the innovation filter leave the planted state easy to forecast? Exploratory follow-up to TP249-cal.

**2. Sample and exclusions.** Constructed sequences using the same generator and fresh seeds. 20 panels per rank at 1.25 SD. Predict from the actual preceding planted vector.

**3. Calibration.** The original five methods missed the strongest signal. This is a separate diagnostic without a new gate.

**4. Result.** **Description.** Even privileged state information predicted levels better than innovations. Innovation errors were near the variance-only reference of one.

| Planted rank | Normalized level error | Normalized innovation error |
| --- | --- | --- |
| 12 | 0.6904179 | 1.019205 |
| 4 | 0.6362848 | 1.002992 |
| 8 | 0.6624336 | 1.014079 |

**5. Competing explanations.** Only the predicted target changes. This check uses a linear predictor with true simulated states, unavailable in recordings.

**6. Engine decision.** Test signal preservation before considering another switch detector. Do not reopen the failed power checks.

**7. Scope.** The diagnostic cannot distinguish every mechanism by which whitening may attenuate a signal.

[TP249-oracle.json](../../../docs/exchange/r44/dec22a/results/TP249-oracle.json) · [REGISTRATION.md](../../../docs/exchange/r44/dec22a/REGISTRATION.md) · [Report builder](../../../scripts/r48_reports.py)
