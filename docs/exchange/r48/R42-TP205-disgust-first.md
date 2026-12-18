# R42-TP205-disgust-first · Does corner training improve disgust strength without sacrificing naming?

**1. Question and prediction.** Does corner training improve disgust strength without sacrificing naming? Descriptive comparison. No new threshold.

**2. Source and size.** Class P. enVENT, 6,600 events from 2,379 writers. TP205-build. Five writer folds. 4.373 seconds.

**3. Registered quantities.**

| Training set or statistic | Naming AUC | Strength gain | Partial rank link |
| --- | --- | --- | --- |
| all | 0.9055241 | 0.09204633 | -0.1424316 |
| corner | 0.8854117 | 0.06683588 | -0.1349652 |
| strong | 0.8995647 | 0.04840375 | -0.1162555 |
| random min | 0.8888837 | 0.03494768 | -0.1659083 |
| random q05 | 0.8910898 | 0.05372509 | -0.1572575 |
| random median | 0.8948766 | 0.06860736 | -0.143768 |
| random q95 | 0.8977772 | 0.08785759 | -0.1308855 |
| random max | 0.899116 | 0.09419006 | -0.1258548 |
| corner minus all | -0.0201124 | -0.02521046 | 0.007466356 |
| corner minus strong | -0.01415297 | 0.01843212 | -0.01870969 |

**4. Verdict.** **description.** The corner gain did not exceed the random-third 95th percentile. Naming AUC 0.88541 was below the random-third fifth percentile 0.89109. The first-panel conjunction failed.

**5. Limit.** A first-panel comparison alone cannot decide the two-source claim. Corner selection and high intensity can overlap. Use out-of-fold logistic probabilities from five writer folds. All other feelings remain negatives. Reuse the penalty of 1 and match 100 random thirds in size. Measure AUC against all other feelings and five-fold strength gain beyond log words inside this feeling. Direction uses the length-adjusted rank link. Random rows show marginal quantiles. Keep the original all-head and strong-third comparisons.

**6. Withholding and release.** Individual records, texts, identities and fitted personal weights stay with the source. All available group statistics are reportable under DC.

**7. Tables and code.** [TP205-disgust-first.json](../../../docs/exchange/r42/block-123/results/TP205-disgust-first.json) · [TOMPATHY_0.3_ENGINE_PACKET_2026-12-18.md](../../../TOMPATHY_0.3_ENGINE_PACKET_2026-12-18.md) · [trials45B-plan.json](../../../docs/exchange/r42/block-123/trials45B-plan.json) · [w39_week42_cpu16.py](../../../scripts/w39_week42_cpu16.py) · [w39_week42_r45_b.py](../../../scripts/w39_week42_r45_b.py) · [w39_week42_r45_heads.py](../../../scripts/w39_week42_r45_heads.py) · [w39_week42_r45_first.py](../../../scripts/w39_week42_r45_first.py) · [w39_week42_r45_trials.py](../../../scripts/w39_week42_r45_trials.py) · [R42-TP205-build.md](../../../docs/exchange/r48/R42-TP205-build.md) · [Report builder](../../../scripts/r48_reports.py)
