# R42-TP185-expect · How did the recorded expect answer vary by feeling within respondents?

**1. Question and prediction.** How did the recorded expect answer vary by feeling within respondents? Compare ordered answers within respondents. The reference is sadness. Other contrasts subtract the second feeling from the first. Intervals cluster by respondent. Predict anger above sadness and fear for cause, and above fear for expectation.

**2. Source and size.** Class P. ISEAR, 7,666 reports from 1,096 respondents. Workstation time 0.034874 minutes. 7217 valid reports, 1061 contributing respondents and 11477 pairs.

**3. Registered quantities.**

| Comparison | Log odds | Lower 95% | Upper 95% | Margin | Smallest recovered | Decision |
| --- | --- | --- | --- | --- | --- | --- |
| anger | -0.7130343 | -0.8894275 | -0.5366411 | unavailable | unavailable | description |
| disgust | -0.5444038 | -0.7283828 | -0.3604249 | unavailable | unavailable | description |
| fear | -0.4120904 | -0.5932119 | -0.2309689 | unavailable | unavailable | description |
| guilt | -0.07354029 | -0.2474561 | 0.1003756 | unavailable | unavailable | description |
| joy | 1.01783 | 0.845185 | 1.190474 | unavailable | unavailable | description |
| shame | -0.4212007 | -0.6005106 | -0.2418909 | unavailable | unavailable | description |
| anger_minus_fear | -0.3009439 | -0.4919868 | -0.1099011 | 0.160475 | 0.3 | missed |

**4. Verdict.** **missed.** Respondents reported lower expectation in anger than in fear, opposite to the prediction.

**5. Limit.** Reported responsibility and expectation are associations within respondents. Use the registered comparison only. Related rows share sources and cannot count as independent replications.

**6. Withholding and release.** Individual records, texts, identities and fitted personal weights stay with the source. All available group statistics are reportable under DC.

**7. Tables and code.** [TP185-expect.json](../../../docs/exchange/r42/block-117/results/TP185-expect.json) · [TOMPATHY_0.3_ENGINE_PACKET_2026-12-15.md](../../../TOMPATHY_0.3_ENGINE_PACKET_2026-12-15.md) · [w39_week42_r44_next.py](../../../scripts/w39_week42_r44_next.py) · [Report builder](../../../scripts/r48_reports.py)
