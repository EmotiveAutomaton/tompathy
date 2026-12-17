# R42-TP185-replay · Does independent logistic regression reproduce the six cause coefficients?

**1. Question and prediction.** Does independent logistic regression reproduce the six cause coefficients? Fit weighted pairs in both directions without penalty or intercept. Compare to three decimals.

**2. Source and size.** Class P. ISEAR, 7,666 reports from 1,096 respondents. Workstation time 0.003971 minutes.

**3. Registered quantities.**

| Feeling | Original | Replay | Matches |
| --- | --- | --- | --- |
| joy | 0.09123253 | 0.09123254 | True |
| fear | -0.0996177 | -0.09961768 | True |
| anger | 2.176024 | 2.176024 | True |
| disgust | 1.712661 | 1.712661 | True |
| shame | -0.4149563 | -0.4149563 | True |
| guilt | -0.8109792 | -0.8109792 | True |

**4. Verdict.** **description.** All six coefficients agree to three decimals.

**5. Limit.** This uses the same respondents as the primary comparison. It supplies no independent replication. Use the registered comparison only. Related rows share sources and cannot count as independent replications.

**6. Withholding and release.** Individual records, texts, identities and fitted personal weights stay with the source. All available group statistics are reportable under DC.

**7. Tables and code.** [TP185-replay.json](../../../docs/exchange/r42/block-118/results/TP185-replay.json) · [TOMPATHY_0.3_ENGINE_PACKET_2026-12-15.md](../../../TOMPATHY_0.3_ENGINE_PACKET_2026-12-15.md) · [w39_week42_r44_pairs.py](../../../scripts/w39_week42_r44_pairs.py) · [Report builder](../../../scripts/r48_reports.py)
