# R42-TP185-cause · How did the recorded cause answer vary by feeling within respondents?

**1. Question and prediction.** How did the recorded cause answer vary by feeling within respondents? Compare ordered answers within respondents. The reference is sadness. Other contrasts subtract the second feeling from the first. Intervals cluster by respondent. Predict anger above sadness and fear for cause, and above fear for expectation.

**2. Source and size.** Class P. ISEAR, 7,666 reports from 1,096 respondents. Workstation time 0.034037 minutes. 6659 valid reports, 1030 contributing respondents and 8704 pairs.

**3. Registered quantities.**

| Comparison | Log odds | Lower 95% | Upper 95% | Margin | Smallest recovered | Decision |
| --- | --- | --- | --- | --- | --- | --- |
| anger | 2.176024 | 1.949389 | 2.402659 | 0.205614 | 0.5 | met |
| disgust | 1.712661 | 1.486989 | 1.938334 | unavailable | unavailable | description |
| fear | -0.0996177 | -0.3040904 | 0.104855 | unavailable | unavailable | description |
| guilt | -0.8109792 | -1.033723 | -0.5882356 | unavailable | unavailable | description |
| joy | 0.09123253 | -0.1088309 | 0.291296 | unavailable | unavailable | description |
| shame | -0.4149563 | -0.6212562 | -0.2086563 | unavailable | unavailable | description |
| anger_minus_fear | 2.275641 | 2.03831 | 2.512973 | 0.219989 | 0.5 | met |

**4. Verdict.** **met.** Respondents more often attributed the cause to another person in anger than in sadness or fear.

**5. Limit.** Reported responsibility and expectation are associations within respondents. Use the registered comparison only. Related rows share sources and cannot count as independent replications.

**6. Withholding and release.** Individual records, texts, identities and fitted personal weights stay with the source. All available group statistics are reportable under DC.

**7. Tables and code.** [TP185-cause.json](../../../docs/exchange/r42/block-117/results/TP185-cause.json) · [TOMPATHY_0.3_ENGINE_PACKET_2026-12-15.md](../../../TOMPATHY_0.3_ENGINE_PACKET_2026-12-15.md) · [w39_week42_r44_next.py](../../../scripts/w39_week42_r44_next.py) · [Report builder](../../../scripts/r48_reports.py)
