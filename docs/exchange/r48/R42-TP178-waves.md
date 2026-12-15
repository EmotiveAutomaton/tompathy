# R42-TP178-waves · Does the worry reading gain a predictive advantage at the next survey wave?

**1. Question and prediction.** Does the worry reading gain a predictive advantage at the next survey wave? Estimate its lead in held-out rank correlation over log length and signed pleasantness, correcting for reader disagreement. Fit current and next worry on the same texts and five writer folds. Subtract current from later for the same 2,000 whole-writer resamples. A second fit adds the current score to the later baseline.

**2. Source and size.** Class P. Real World Worry Waves, CC BY 4.0. The outcomes are the writers’ own worry ratings. The original 6,693 narratives supply 6,692 usable meter ratings. 1,152 writers observed three times. Each writer contributes two transitions, for 2,304 rows. Each transition uses only texts from its earlier wave.

**3. Registered quantities.**

**December 14 correction.** The corrected interval for the comparison adjusted for a noisy current score is withdrawn. One of its 2,000 bootstrap draws had an undefined correction factor. The primary comparison and the control treating the current score as exact have finite draws. [Verification](R42-TP178-factor-validity.md)

| Later baseline | Current corrected lead | Later corrected lead | Later minus current | Lower 95% | Upper 95% |
| --- | --- | --- | --- | --- | --- |
| primary | 0.1756497 | 0.1197822 | -0.05586749 | -0.08891619 | -0.02343626 |
| current-score | 0.1756497 | -0.5967399 | -0.7723896 | -0.8181396 | -0.7263284 |

**4. Verdict.** **predicted increase loses.** The primary lead fell from .175650 to .119782. The change of −.055867 has a paired interval of −.088916 to −.023436. The prediction of an increase loses by the below-zero rule. The interval also lies within ±.097484 in magnitude.

**5. Limit.** The primary result applies to two adjacent survey transitions. Stable writer differences and a common wave trend can contribute. The conditional arm assumes across-wave repeatability (.257462) measures current-score reliability, which can exaggerate the correction if worry genuinely changes. TP178-cal recovered a planted coefficient of .20 in 20/20 panels and .10 in 0/20 at the positive margin .097484. Apply the specified directional loss first. The size of the negative effect has no separate calibrated claim.

**6. Withholding and release.** Individual records, texts, identities and fitted personal weights stay with the source. All available group statistics are reportable under DC.

**7. Tables and code.** [TP178-waves.json](../../../docs/exchange/r42/block-39/results/TP178-waves.json) · [w39_week42_topup_lag.py](../../../scripts/w39_week42_topup_lag.py) · [R42-TP178-cal.md](../../../docs/exchange/r48/R42-TP178-cal.md) · [R42-TP163-TP94a.md](../../../docs/exchange/r48/R42-TP163-TP94a.md) · [w39_week42_worry_sensitivity_registration.json](../../../scripts/w39_week42_worry_sensitivity_registration.json) · [Report builder](../../../scripts/r48_reports.py)
