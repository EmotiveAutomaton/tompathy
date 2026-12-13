# R42-TP179-cal · What vote effect can the second draw recover when a mark is uncommon?

**1. Question and prediction.** What vote effect can the second draw recover when a mark is uncommon? Replay the supplied vote simulation at 20,000 battles. For each prevalence, take the median fitted log odds at the smallest planted odds ratio recovered in at least 16 of 20 trials. The fit requires the larger of that margin and .187.

**2. Source and size.** Class P. Constructed answer pairs using the registered second draw’s size. Held-out human votes and marks enter a later unit. Seventeen simulation cells with 20 replicates each, including ten cells in the planted-odds grid.

**3. Registered quantities.**

| Mark prevalence | Smallest recovered odds ratio | Recoveries | Trials | Log-odds margin |
| --- | --- | --- | --- | --- |
| 0.05 | 1.5 | 19 | 20 | 0.413258 |
| 0.10 | 1.2 | 19 | 20 | 0.187141 |

**4. Verdict.** **calibration filed.** At 5% prevalence the margin is .413258, and at 10% it is .187141. Each qualifying size was detected in 19/20 trials.

**5. Limit.** The second draw’s actual mark frequency and vote association await reader B. The two simulated frequencies bracket only the tested conditions. TP162 used the same supplied operator. The original .187 threshold remains the registered minimum.

**6. Withholding and release.** Individual records, texts, identities and fitted personal weights stay with the source. All available group statistics are reportable under DC.

**7. Tables and code.** [TP179-cal.json](../../../docs/exchange/r42/block-38/results/TP179-cal.json) · [w39_week42_topup_vote_cal.py](../../../scripts/w39_week42_topup_vote_cal.py) · [R42-TP179-draw.md](../../../docs/exchange/r48/R42-TP179-draw.md) · [TP179-cal-worlds.csv](../../../docs/exchange/r42/block-38/tables/TP179-cal-worlds.csv) · [Report builder](../../../scripts/r48_reports.py)
