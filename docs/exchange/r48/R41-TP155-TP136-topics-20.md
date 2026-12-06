# R41-TP155-TP136-topics-20 · Does earlier writing predict the writer's later mix?

**1. Question and prediction.** Does earlier writing predict the writer's later mix? Compare own history with a stranger and the dated community at 20 openings per stretch.

**2. Source and size.** Class P. Open Blog Authorship Corpus. The target is a later stretch of the same writer's openings. 98,703 eligible openings from 520 writers.

**3. Registered quantities.**

| Comparison | Gain or growth | 95% lower | 95% upper | Shuffle passes | Shuffles | Disposition |
| --- | --- | --- | --- | --- | --- | --- |
| own_minus_stranger | 1.032159 | 1.010392 | 1.051825 | 0 | 200 | met |
| own_minus_community | 0.4339414 | 0.3866409 | 0.4792235 | 0 | 200 | met |
| adds_to_last | 0.3013337 | 0.2760065 | 0.328169 | 0 | 200 | descriptive |
| drifts | 0.1712747 | -0.06041828 | 0.4081955 | 0 | 200 | descriptive |
| returns_to_own | 0.1712747 | -0.06041828 | 0.4081955 | 0 | 200 | descriptive |

**4. Verdict.** **2 of two forecast rules met.** Own history gained 1.03216 over strangers and 0.43394 over the dated community.

**5. Limit.** Monthly adjustment uses all available source openings from other writers. A month without another writer supplies no drift observation. Drift interpretation waits for the source-shape simulation. Text also reflects what happened to the writer. Drift remains descriptive. Reader-specific valid marks can change the eligible roster. The registered ten-opening comparison on reader B's marks passed against both reference forecasts.

**6. Withholding and release.** Individual records, texts, identities and fitted personal weights stay with the source. All available group statistics are reportable under DC.

**7. Tables and code.** [TP155-TP136-topics-20.json](../../../docs/exchange/r41/block-28/results/TP155-TP136-topics-20.json) · [w39_week41_setpoint.py](../../../scripts/w39_week41_setpoint.py) · [Report builder](../../../scripts/r48_reports.py)
