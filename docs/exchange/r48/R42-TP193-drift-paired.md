# R42-TP193-drift-paired · Does the median repeatability gap persist when writers are resampled together?

**1. Question and prediction.** Does the median repeatability gap persist when writers are resampled together? Exploratory after TP193-drift. A negative median may depend on the sampled writers.

**2. Source and size.** Class P. Open blog openings, fixed need scores and Q85 pleasantness. 852 writers, 138,829 priority openings, 19 tags.

**3. Registered quantities.**

| Tag | Gap | Lower 95% | Upper 95% | Simultaneous lower | Simultaneous upper |
| --- | --- | --- | --- | --- | --- |
| acceptance | 0.01918166 | -0.04929033 | 0.08841721 | -0.08621096 | 0.1245743 |
| approval | -0.04965401 | -0.1199625 | 0.02189059 | -0.1550466 | 0.05573861 |
| competition | -0.04647221 | -0.1156103 | 0.02338085 | -0.1518648 | 0.05892041 |
| contact | -0.06655484 | -0.1297198 | -0.004594325 | -0.1719475 | 0.03883778 |
| curiosity | -0.07003713 | -0.1383887 | -0.0009091732 | -0.1754297 | 0.03535549 |
| family | -0.1086839 | -0.1818254 | -0.0332339 | -0.2140765 | -0.003291233 |
| food | -0.05955236 | -0.128495 | 0.005091003 | -0.164945 | 0.04584026 |
| health | -0.01111633 | -0.07727084 | 0.05539446 | -0.1165089 | 0.09427629 |
| honor | -0.02135337 | -0.0908031 | 0.04623835 | -0.126746 | 0.08403925 |
| idealism | -0.02738658 | -0.09799597 | 0.03913195 | -0.1327792 | 0.07800604 |
| indep | -0.03113677 | -0.09572751 | 0.03629028 | -0.1365294 | 0.07425585 |
| order | -0.01596822 | -0.08374123 | 0.04986516 | -0.1213608 | 0.0894244 |
| power | -0.01999439 | -0.08556537 | 0.05336592 | -0.125387 | 0.08539823 |
| rest | -0.004127358 | -0.06698921 | 0.06050554 | -0.10952 | 0.1012653 |
| romance | -0.09426784 | -0.1640043 | -0.02528573 | -0.1996605 | 0.01112478 |
| savings | -0.03215857 | -0.09289963 | 0.02941176 | -0.1375512 | 0.07323405 |
| serenity | -0.05272574 | -0.121844 | 0.01310877 | -0.1581184 | 0.05266688 |
| status | -0.08102014 | -0.1485443 | -0.01702715 | -0.1864128 | 0.02437248 |
| tranquility | -0.08853066 | -0.1497161 | -0.0289913 | -0.1939233 | 0.01686196 |

**4. Verdict.** **description.** Median gap -0.04647, paired 95% interval [-0.07078, -0.02038]. Only family stayed below zero in the simultaneous band. All 2,000 draws had at least ten negative gaps.

**5. Limit.** Both measures are reader scores. Chronological separation can change the topics covered. No direct measurement of mood, elapsed time or cause. TP193-drift. Draw whole writers with replacement, seed 0, retaining all tags and halves together. Percentile intervals and a common 95th percentile maximum absolute error band. Counts in the aggregate run from zero to 19 negative gaps.

**6. Withholding and release.** Individual records, texts, identities and fitted personal weights stay with the source. All available group statistics are reportable under DC.

**7. Tables and code.** [TP193-drift-paired.json](../../../docs/exchange/r42/block-122/results/TP193-drift-paired.json) · [TOMPATHY_0.3_ENGINE_PACKET_2026-12-15.md](../../../TOMPATHY_0.3_ENGINE_PACKET_2026-12-15.md) · [w39_week42_r44_drift.py](../../../scripts/w39_week42_r44_drift.py) · [w39_week42_cpu16.py](../../../scripts/w39_week42_cpu16.py) · [pairedA-plan.json](../../../docs/exchange/r42/block-122/pairedA-plan.json) · [IMPLEMENTATION.md](../../../docs/exchange/r42/block-122/IMPLEMENTATION.md) · [w39_week42_r44_drift_paired.py](../../../scripts/w39_week42_r44_drift_paired.py) · [PAIRED_WRITERS.md](../../../docs/exchange/r42/block-122/PAIRED_WRITERS.md) · [Report builder](../../../scripts/r48_reports.py)
