# R41-TP154-TP136-needs-W · Does earlier writing predict the writer's later mix?

**1. Question and prediction.** Does earlier writing predict the writer's later mix? Compare own history with a stranger and the dated community at 10 openings per stretch.

**2. Source and size.** Class P. Open Blog Authorship Corpus. The target is a later stretch of the same writer's openings. 81,306 eligible openings from 454 writers.

**3. Registered quantities.**

| Comparison | Gain or growth | 95% lower | 95% upper | Shuffle passes | Shuffles | Disposition |
| --- | --- | --- | --- | --- | --- | --- |
| own_minus_stranger | 0.7503378 | 0.7297413 | 0.7710789 | 0 | 200 | met |
| own_minus_community | 0.3243909 | 0.2847337 | 0.3658729 | 0 | 200 | met |
| adds_to_last | 0.4886081 | 0.4569747 | 0.5210753 | 0 | 200 | descriptive |
| drifts | -0.1771242 | -0.8182537 | 0.4616869 | 0 | 200 | descriptive |
| returns_to_own | -0.1771242 | -0.8182537 | 0.4616869 | 0 | 200 | descriptive |

**4. Verdict.** **2 of two forecast rules met.** Own history gained 0.75034 over strangers and 0.32439 over the dated community.

**5. Limit.** Monthly adjustment uses all available source openings from other writers. A month without another writer supplies no drift observation. Drift interpretation waits for the source-shape simulation. Text also reflects what happened to the writer. Drift remains descriptive. Reader-specific valid marks can change the eligible roster. The registered ten-opening comparison on reader B's marks passed against both reference forecasts.

**6. Withholding and release.** Individual records, texts, identities and fitted personal weights stay with the source. All available group statistics are reportable under DC.

**7. Tables and code.** [TP154-TP136-needs-W.json](../../../docs/exchange/r41/block-27/results/TP154-TP136-needs-W.json) · [w39_week41_setpoint.py](../../../scripts/w39_week41_setpoint.py) · [Report builder](../../../scripts/r48_reports.py)
