# R42-TP194-raw · Does the reading improve next-wave prediction when the current worry score is known?

**1. Question and prediction.** Does the reading improve next-wave prediction when the current worry score is known? Use the same held-out forecasts without a correction for reader disagreement. Show Spearman correlations and take paired differences after flooring each skill at zero. Lead compares the reading alone with the baseline. Added skill compares their combination with the baseline.

**2. Source and size.** Class P. Real World Worry Waves. Forecast the next report from the earlier text, keeping the current worry score in the comparison. 1,152 writers with three waves each, giving 2,304 adjacent transitions in five writer folds. Each of 2,000 draws resamples whole writers.

**3. Registered quantities.**

| Quantity | Estimate | Lower 95% | Upper 95% | Used draws | Omitted |
| --- | --- | --- | --- | --- | --- |
| Reading | 0.3779014 | 0.3448597 | 0.4093952 | 2000 | 0 |
| Baseline with current worry | 0.5904548 | 0.5614589 | 0.6168292 | 2000 | 0 |
| Combined | 0.5909055 | 0.5628499 | 0.6176479 | 2000 | 0 |
| Reading minus baseline | -0.2125534 | -0.2417565 | -0.1809207 | 2000 | 0 |
| Combined minus baseline | 0.0004506749 | -0.004304156 | 0.005459031 | 2000 | 0 |

**4. Verdict.** **description.** With current worry known, the reading showed no clear added skill for the next wave. The gain was .000451 with interval [−.004304, .005459].

**5. Limit.** All 2,000 draws were valid. The interval concerns these fitted forecasts in one survey and cannot establish that the population effect is exactly zero. The corrected companion omits one undefined factor. This uncorrected comparison uses every draw.

**6. Withholding and release.** Individual records, texts, identities and fitted personal weights stay with the source. All available group statistics are reportable under DC.

**7. Tables and code.** [TP194-raw.json](../../../docs/exchange/r42/block-99/results/TP194-raw.json) · [TOMPATHY_0.3_ENGINE_PACKET_2026-12-15.md](../../../TOMPATHY_0.3_ENGINE_PACKET_2026-12-15.md) · [w39_week42_r44_forecast.py](../../../scripts/w39_week42_r44_forecast.py) · [w39_week42_topup_lag.py](../../../scripts/w39_week42_topup_lag.py) · [R42-TP178-waves.md](../../../docs/exchange/r48/R42-TP178-waves.md) · [R42-TP178-factor-validity.md](../../../docs/exchange/r48/R42-TP178-factor-validity.md) · [R42-TP194-arm.md](../../../docs/exchange/r48/R42-TP194-arm.md) · [Report builder](../../../scripts/r48_reports.py)
