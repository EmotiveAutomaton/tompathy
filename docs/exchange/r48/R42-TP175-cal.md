# R42-TP175-cal · Can the registered event test recover a need signal at the observed ISEAR source shape?

**1. Question and prediction.** Can the registered event test recover a need signal at the observed ISEAR source shape? Run the supplied simulation on the bound event counts, response scales and indicator frequency. Keep the .010 gain rule, rotation control and writer-disjoint folds.

**2. Source and size.** Class P. Synthetic event panels shaped to the ISEAR binding, using no participant records in the calibration. 1,096 simulated writers, seven feelings, five score columns and 20 datasets per cell.

**3. Registered quantities.**

| World | Size | Datasets | Fraction met | Median gain | 95th percentile of gain |
| --- | --- | --- | --- | --- | --- |
| NONE | 0 | 20 | 0.0500 | 0.003753 | 0.012413 |
| FEEL | 0.3 | 20 | 0.0000 | -0.002454 | -0.000301 |
| FEEL | 0.5 | 20 | 0.0000 | -0.000320 | 0.002594 |
| STYLE | 0.3 | 20 | 0.0000 | 0.037870 | 0.050049 |
| STYLE | 0.5 | 20 | 0.0000 | 0.069551 | 0.092978 |
| OTHER | 0.3 | 20 | 0.0000 | 0.043756 | 0.055099 |
| OTHER | 0.5 | 20 | 0.0000 | 0.083735 | 0.100960 |
| CHAN | 0.3 | 20 | 0.0000 | -0.004772 | -0.003350 |
| CHAN | 0.5 | 20 | 0.0000 | -0.002380 | -0.001610 |
| NEED | 0.03 | 20 | 0.1000 | 0.006996 | 0.018551 |
| NEED | 0.05 | 20 | 0.9500 | 0.025452 | 0.032797 |
| NEED | 0.1 | 20 | 1.0000 | 0.066208 | 0.078370 |
| NEED | 0.2 | 20 | 1.0000 | 0.162685 | 0.172711 |
| NEED | 0.3 | 20 | 1.0000 | 0.251946 | 0.261806 |
| NEED | 0.5 | 20 | 1.0000 | 0.439414 | 0.442675 |
| BOTH | 0.3 | 20 | 1.0000 | 0.070188 | 0.075441 |

**4. Verdict.** **calibration passed.** The most false positives seen in any null cell were 1 of 20. The smallest planted need size detected in at least 16 of 20 datasets was 0.05.

**5. Limit.** This calibration sets eligibility for the empirical ISEAR comparison. It does not measure a need effect in the participants. The qualification replay used the bundle defaults. This run used the observed missingness and indicator frequencies.

**6. Withholding and release.** Individual records, texts, identities and fitted personal weights stay with the source. All available group statistics are reportable under DC.

**7. Tables and code.** [TP175-cal.json](../../../docs/exchange/r42/block-33/results/TP175-cal.json) · [w39_week42_topup_cal.py](../../../scripts/w39_week42_topup_cal.py) · [R42-TP175-bind.md](../../../docs/exchange/r48/R42-TP175-bind.md) · [TP175-cal-simulation.csv](../../../docs/exchange/r42/block-33/tables/TP175-cal-simulation.csv) · [Report builder](../../../scripts/r48_reports.py)
