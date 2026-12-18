# R42-TP205-shame-first · Does corner training improve shame strength without sacrificing naming?

**1. Question and prediction.** Does corner training improve shame strength without sacrificing naming? Descriptive comparison. No new threshold.

**2. Source and size.** Class P. enVENT, 6,600 events from 2,379 writers. TP205-build. Five writer folds. 3.460 seconds.

**3. Registered quantities.**

| Training set or statistic | Naming AUC | Strength gain | Partial rank link |
| --- | --- | --- | --- |
| all | 0.8308096 | 0.09643015 | -0.07588528 |
| corner | 0.7705087 | 0.04400443 | -0.0617567 |
| strong | 0.7862517 | -0.04435901 | -0.02568882 |
| random min | 0.7812953 | -0.05335335 | -0.1643776 |
| random q05 | 0.7865852 | -0.03787894 | -0.1185441 |
| random median | 0.7999322 | 0.03977289 | -0.06834712 |
| random q95 | 0.8100513 | 0.1262483 | -0.01044225 |
| random max | 0.8124507 | 0.1677529 | 0.01579085 |
| corner minus all | -0.06030097 | -0.05242571 | 0.01412858 |
| corner minus strong | -0.01574301 | 0.08836344 | -0.03606788 |

**4. Verdict.** **description.** The corner gain did not exceed the random-third 95th percentile. Naming AUC 0.77051 was below the random-third fifth percentile 0.78659. The first-panel conjunction failed.

**5. Limit.** A first-panel comparison alone cannot decide the two-source claim. Corner selection and high intensity can overlap. Use out-of-fold logistic probabilities from five writer folds. All other feelings remain negatives. Reuse the penalty of 1 and match 100 random thirds in size. Measure AUC against all other feelings and five-fold strength gain beyond log words inside this feeling. Direction uses the length-adjusted rank link. Random rows show marginal quantiles. Keep the original all-head and strong-third comparisons.

**6. Withholding and release.** Individual records, texts, identities and fitted personal weights stay with the source. All available group statistics are reportable under DC.

**7. Tables and code.** [TP205-shame-first.json](../../../docs/exchange/r42/block-123/results/TP205-shame-first.json) · [TOMPATHY_0.3_ENGINE_PACKET_2026-12-18.md](../../../TOMPATHY_0.3_ENGINE_PACKET_2026-12-18.md) · [trials45B-plan.json](../../../docs/exchange/r42/block-123/trials45B-plan.json) · [w39_week42_cpu16.py](../../../scripts/w39_week42_cpu16.py) · [w39_week42_r45_b.py](../../../scripts/w39_week42_r45_b.py) · [w39_week42_r45_heads.py](../../../scripts/w39_week42_r45_heads.py) · [w39_week42_r45_first.py](../../../scripts/w39_week42_r45_first.py) · [w39_week42_r45_trials.py](../../../scripts/w39_week42_r45_trials.py) · [R42-TP205-build.md](../../../docs/exchange/r48/R42-TP205-build.md) · [Report builder](../../../scripts/r48_reports.py)
