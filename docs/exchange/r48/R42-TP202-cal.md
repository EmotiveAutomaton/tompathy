# R42-TP202-cal · How large a planted link can the contrast recover?

**1. Question and prediction.** How large a planted link can the contrast recover? The contrast should carry information about reported intensity beyond length.

**2. Source and size.** Class P. Constructed worlds following the two TP188 sample layouts. 360 simulations. 1079.848 seconds.

**3. Registered quantities.**

| Layout | Signal | Trials | Met | Void | Median gain | 95th percentile |
| --- | --- | --- | --- | --- | --- | --- |
| shame | noise | 20 | 0 | 0 | -0.01514639 | 0.01354453 |
| shame | common | 20 | 0 | 0 | -0.01106524 | 0.007428265 |
| shame | typical | 20 | 1 | 0 | -0.004581135 | 0.01757383 |
| shame | length | 20 | 1 | 0 | -0.009628903 | 0.02568817 |
| shame | 0.1 | 20 | 12 | 0 | 0.07236993 | 0.09286147 |
| shame | 0.15 | 20 | 20 | 0 | 0.1334604 | 0.1467387 |
| shame | 0.2 | 20 | 20 | 0 | 0.1718147 | 0.2060221 |
| shame | 0.3 | 20 | 20 | 0 | 0.2832178 | 0.3114533 |
| shame | own | 20 | 20 | 0 | 0.1580109 | 0.2079142 |
| anger | noise | 20 | 0 | 0 | -0.005445568 | 0.01789569 |
| anger | common | 20 | 0 | 0 | -0.004039981 | 0.00361802 |
| anger | typical | 20 | 0 | 0 | -0.004695728 | 0.0005489297 |
| anger | length | 20 | 0 | 0 | -0.003300668 | 0.001097707 |
| anger | 0.1 | 20 | 0 | 0 | 0.02982845 | 0.03660155 |
| anger | 0.15 | 20 | 20 | 0 | 0.06426691 | 0.09274694 |
| anger | 0.2 | 20 | 20 | 0 | 0.1090209 | 0.118969 |
| anger | 0.3 | 20 | 20 | 0 | 0.1976259 | 0.2175031 |
| anger | own | 20 | 19 | 0 | 0.1049746 | 0.1430497 |

**4. Verdict.** **calibration.** Both layouts recovered .15. The largest null margin was 0.025688. Planting a link in only the own reading gave 20 of 20 hits on the smaller layout and 19 of 20 on the larger.

**5. Limit.** Intensity is one retrospective answer. A contrast can perform well on the strength of the own channel alone. 20 trials per cell. Compare 50 rotations against the contrast and require the registered gain and uncertainty checks. Pool the largest null 95th percentile across both layouts. Require rising sensitivity and 16 recoveries per layout.

**6. Withholding and release.** Individual records, texts, identities and fitted personal weights stay with the source. All available group statistics are reportable under DC.

**7. Tables and code.** [TP202-cal.json](../../../docs/exchange/r42/block-127/results/TP202-cal.json) · [TOMPATHY_0.3_ENGINE_PACKET_2026-12-18.md](../../../TOMPATHY_0.3_ENGINE_PACKET_2026-12-18.md) · [w39_week42_r45_contrast.py](../../../scripts/w39_week42_r45_contrast.py) · [R42-TP212-ints.md](../../../docs/exchange/r48/R42-TP212-ints.md) · [Report builder](../../../scripts/r48_reports.py)
