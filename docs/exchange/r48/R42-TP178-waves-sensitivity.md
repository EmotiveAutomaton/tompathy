# R42-TP178-waves-sensitivity · Does the worry result persist across transitions and reliability assumptions?

**1. Question and prediction.** Does the worry result persist across transitions and reliability assumptions? Report the primary comparison separately on waves 1 to 2 and 2 to 3. For pooled transitions retain the conditional comparison with the current self-report in the later baseline, changing only its assumed reliability to 1. Use 2,000 paired whole-writer draws and seed 0. Include the two existing pooled results by reference.

**2. Source and size.** Class P. Real World Worry Waves. Exploratory follow-up to the pooled result. 1,152 writers and 2,304 adjacent transitions. Each separate transition has 1,152 writers.

**3. Registered quantities.**

**December 14 correction.** The corrected interval for the comparison adjusted for a noisy current score is withdrawn. One of its 2,000 bootstrap draws had an undefined correction factor. The primary comparison and the control treating the current score as exact have finite draws. [Verification](R42-TP178-factor-validity.md)

| Comparison | Current lead | Later lead | Later minus current | Lower 95% | Upper 95% |
| --- | --- | --- | --- | --- | --- |
| current-score | 0.1756497 | -0.5967399 | -0.7723896 | -0.8181396 | -0.7263284 |
| primary | 0.1756497 | 0.1197822 | -0.05586749 | -0.08891619 | -0.02343626 |
| current-score-exact | 0.1756497 | -0.2125678 | -0.3882174 | -0.4371382 | -0.3394264 |
| wave-1-to-2 | 0.2409017 | 0.1637958 | -0.07710589 | -0.1312247 | -0.02473732 |
| wave-2-to-3 | 0.07309557 | 0.07013458 | -0.002960983 | -0.05018049 | 0.04523689 |

**4. Verdict.** **exploratory.** The lead fell by .07711 from wave 1 to 2. The .00296 decrease from 2 to 3 was inconclusive. Treating the current score as exact reduced the pooled conditional decrease from .77239 to .38822.

**5. Limit.** Individual transitions use pointwise intervals. The two pooled analyses assume different reliabilities for the current self-report. An independent measure of that reliability is needed. The paired tables do not save the correction factors. A separate numerical check is queued before interpreting the conditional magnitudes. The primary and current-score rows are from TP178-waves. No fitted reader or threshold changed.

**6. Withholding and release.** Individual records, texts, identities and fitted personal weights stay with the source. All available group statistics are reportable under DC.

**7. Tables and code.** [TP178-waves-sensitivity.json](../../../docs/exchange/r42/block-41/results/TP178-waves-sensitivity.json) · [w39_week42_worry_sensitivity_registration.json](../../../scripts/w39_week42_worry_sensitivity_registration.json) · [w39_week42_topup_lag.py](../../../scripts/w39_week42_topup_lag.py) · [R42-TP178-waves.md](../../../docs/exchange/r48/R42-TP178-waves.md) · [Report builder](../../../scripts/r48_reports.py)
