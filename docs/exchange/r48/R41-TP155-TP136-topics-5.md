# R41-TP155-TP136-topics-5 · Does earlier writing predict the writer's later mix?

**1. Question and prediction.** Does earlier writing predict the writer's later mix? Compare own history with a stranger and the dated community at 5 openings per stretch.

**2. Source and size.** Class P. Open Blog Authorship Corpus. The target is a later stretch of the same writer's openings. 98,703 eligible openings from 520 writers.

**3. Registered quantities.**

| Comparison | Gain or growth | 95% lower | 95% upper | Shuffle passes | Shuffles | Disposition |
| --- | --- | --- | --- | --- | --- | --- |
| own_minus_stranger | 0.5178138 | 0.4958859 | 0.5395083 | 0 | 200 | met |
| own_minus_community | 0.2458798 | 0.2156075 | 0.276328 | 0 | 200 | met |
| adds_to_last | 0.583804 | 0.5579254 | 0.6107279 | 0 | 200 | descriptive |
| drifts | 0.1633674 | -0.1578002 | 0.5022735 | 0 | 200 | descriptive |
| returns_to_own | 0.1633674 | -0.1578002 | 0.5022735 | 0 | 200 | descriptive |

**4. Verdict.** **2 of two forecast rules met.** Own history gained 0.51781 over strangers and 0.24588 over the dated community.

**5. Limit.** Monthly adjustment uses all available source openings from other writers. A month without another writer supplies no drift observation. Drift interpretation waits for the source-shape simulation. Text also reflects what happened to the writer. Drift remains descriptive. Reader-specific valid marks can change the eligible roster. The registered ten-opening comparison on reader B's marks passed against both reference forecasts.

**6. Withholding and release.** Individual records, texts, identities and fitted personal weights stay with the source. All available group statistics are reportable under DC.

**7. Tables and code.** [TP155-TP136-topics-5.json](../../../docs/exchange/r41/block-28/results/TP155-TP136-topics-5.json) · [w39_week41_setpoint.py](../../../scripts/w39_week41_setpoint.py) · [Report builder](../../../scripts/r48_reports.py)
