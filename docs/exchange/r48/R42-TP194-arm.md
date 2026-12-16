# R42-TP194-arm · What is the corrected forecast interval when current worry is known?

**1. Question and prediction.** What is the corrected forecast interval when current worry is known? Count and omit draws with an undefined correction factor. Withhold the interval if at least 1% are undefined. Reproduce the original later lead and the paired change using the same folds and draws. The lead subtracts corrected baseline skill from reading skill.

**2. Source and size.** Class P. Real World Worry Waves. Forecast the next report from the earlier text, keeping the current worry score in the comparison. 1,152 writers with three waves each, giving 2,304 adjacent transitions in five writer folds. Each of 2,000 draws resamples whole writers.

**3. Registered quantities.**

| Quantity | Estimate | Lower 95% | Upper 95% | Used draws | Omitted |
| --- | --- | --- | --- | --- | --- |
| Conditional lead | -0.5967399 | -0.6270605 | -0.5649713 | 1999 | 1 |
| Later minus current lead | -0.7723896 | -0.8181413 | -0.7263253 | 1999 | 1 |

**4. Verdict.** **description.** One draw was undefined (0.05%). In the remaining 1,999, the corrected conditional lead was −.596740 with interval [−.627060, −.564971].

**5. Limit.** Using stability across waves as reliability can overcorrect for noise when real worry changes. The comparison between separate predictors differs from adding the reading to the baseline. TP178 withdrew the original interval. This explicitly revised interval leaves the historical result intact. The raw companion gives the incremental comparison.

**6. Withholding and release.** Individual records, texts, identities and fitted personal weights stay with the source. All available group statistics are reportable under DC.

**7. Tables and code.** [TP194-arm.json](../../../docs/exchange/r42/block-99/results/TP194-arm.json) · [TOMPATHY_0.3_ENGINE_PACKET_2026-12-15.md](../../../TOMPATHY_0.3_ENGINE_PACKET_2026-12-15.md) · [w39_week42_r44_forecast.py](../../../scripts/w39_week42_r44_forecast.py) · [w39_week42_topup_lag.py](../../../scripts/w39_week42_topup_lag.py) · [R42-TP178-waves.md](../../../docs/exchange/r48/R42-TP178-waves.md) · [R42-TP178-factor-validity.md](../../../docs/exchange/r48/R42-TP178-factor-validity.md) · [Report builder](../../../scripts/r48_reports.py)
