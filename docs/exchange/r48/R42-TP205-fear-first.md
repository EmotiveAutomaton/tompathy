# R42-TP205-fear-first · Does corner training improve fear strength without sacrificing naming?

**1. Question and prediction.** Does corner training improve fear strength without sacrificing naming? Descriptive comparison. No new threshold.

**2. Source and size.** Class P. enVENT, 6,600 events from 2,379 writers. TP205-build. Five writer folds. 4.421 seconds.

**3. Registered quantities.**

| Training set or statistic | Naming AUC | Strength gain | Partial rank link |
| --- | --- | --- | --- |
| all | 0.8509602 | 0.003625711 | 0.02501129 |
| corner | 0.8270939 | 0.02660712 | 0.08399066 |
| strong | 0.8290693 | 0.0004578743 | 0.04018599 |
| random min | 0.8242227 | -0.01466069 | 0.001607697 |
| random q05 | 0.8283456 | -0.00594492 | 0.00939906 |
| random median | 0.8331764 | 0.002340788 | 0.02919641 |
| random q95 | 0.8386495 | 0.01524728 | 0.05183794 |
| random max | 0.8405698 | 0.0278387 | 0.0600191 |
| corner minus all | -0.02386627 | 0.02298141 | 0.05897937 |
| corner minus strong | -0.001975357 | 0.02614924 | 0.04380467 |

**4. Verdict.** **description.** The corner gain exceeded the random-third 95th percentile. Naming AUC 0.82709 was below the random-third fifth percentile 0.82835. The first-panel conjunction failed.

**5. Limit.** A first-panel comparison alone cannot decide the two-source claim. Corner selection and high intensity can overlap. Use out-of-fold logistic probabilities from five writer folds. All other feelings remain negatives. Reuse the penalty of 1 and match 100 random thirds in size. Measure AUC against all other feelings and five-fold strength gain beyond log words inside this feeling. Direction uses the length-adjusted rank link. Random rows show marginal quantiles. Keep the original all-head and strong-third comparisons.

**6. Withholding and release.** Individual records, texts, identities and fitted personal weights stay with the source. All available group statistics are reportable under DC.

**7. Tables and code.** [TP205-fear-first.json](../../../docs/exchange/r42/block-123/results/TP205-fear-first.json) · [TOMPATHY_0.3_ENGINE_PACKET_2026-12-18.md](../../../TOMPATHY_0.3_ENGINE_PACKET_2026-12-18.md) · [trials45B-plan.json](../../../docs/exchange/r42/block-123/trials45B-plan.json) · [w39_week42_cpu16.py](../../../scripts/w39_week42_cpu16.py) · [w39_week42_r45_b.py](../../../scripts/w39_week42_r45_b.py) · [w39_week42_r45_heads.py](../../../scripts/w39_week42_r45_heads.py) · [w39_week42_r45_first.py](../../../scripts/w39_week42_r45_first.py) · [w39_week42_r45_trials.py](../../../scripts/w39_week42_r45_trials.py) · [R42-TP205-build.md](../../../docs/exchange/r48/R42-TP205-build.md) · [Report builder](../../../scripts/r48_reports.py)
