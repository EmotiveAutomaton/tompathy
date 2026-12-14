# R42-TP181-TP10-unseen · Does the eight-rating lead survive excluding all training and development writers?

**1. Question and prediction.** Does the eight-rating lead survive excluding all training and development writers? Exploratory. Estimate the mean corrected lead against signed pleasantness and log length in five writer folds restricted to these events. Hold full-sample agreement fixed at .93375707189329. Report ordinary lead, added skill, RMSE, 2,000 paired draws and 200 shuffles. No inherited sample-size margin.

**2. Source and size.** Class P. crowd-enVent, original TP10 report-level holdout. Of 1,200 original writers, 567 had a training report and 61 had a development report. This check uses the remaining 572.

**3. Registered quantities.**

| Appraisal | Lead | Lower 95% | Upper 95% | Corrected lead | Lower 95% | Upper 95% | Added skill | Lower 95% | Upper 95% |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Mean | 0.11687 | 0.08669968 | 0.1467532 | 0.1017301 | 0.0709652 | 0.1316282 | 0.1518275 | 0.1311381 | 0.172343 |
| goal_support | 0.06486966 | 0.01078489 | 0.1200309 | 0.04584101 | -0.009248834 | 0.1023541 | 0.09584923 | 0.06357667 | 0.1308113 |
| other_responsblt | 0.4100244 | 0.3068137 | 0.5042261 | 0.4082561 | 0.3032907 | 0.5042261 | 0.4080132 | 0.3110862 | 0.4964125 |
| pleasantness | -0.04580926 | -0.08582849 | -0.003256843 | -0.07224018 | -0.1129944 | -0.02902063 | 0.03035516 | 0.01163665 | 0.0515731 |
| self_responsblt | 0.1660401 | 0.07709789 | 0.2518521 | 0.1542019 | 0.06309661 | 0.2419734 | 0.1953807 | 0.1346441 | 0.2557673 |
| social_norms | 0.09419705 | 0.02164005 | 0.162437 | 0.08200639 | 0.008175413 | 0.1515374 | 0.1104435 | 0.05670612 | 0.1628596 |
| standards | 0.01638504 | -0.04239317 | 0.0754435 | -0.001393684 | -0.06039137 | 0.06000599 | 0.07791969 | 0.04703338 | 0.1107834 |
| suddenness | 0.2536253 | 0.1730231 | 0.335073 | 0.2451641 | 0.1629098 | 0.3273543 | 0.2477882 | 0.1788395 | 0.3191111 |
| unpleasantness | -0.02437201 | -0.07289265 | 0.02381843 | -0.04799469 | -0.09726574 | 0.001142355 | 0.04887039 | 0.02620364 | 0.07341803 |

**4. Verdict.** **exploratory.** The mean corrected lead was 0.10173 (95% interval 0.07097 to 0.13163). The eight-feature RMSE was 1.28659.

**5. Limit.** An interval above zero supports an advantage in the unseen subset. This is not a paired comparison with the 628 excluded writers. The test reports were used in the original model comparison. The full audit retained a corrected lead of .11253. Of 1,200 writers, 567 also had a training report and 61 had a development report.

**6. Withholding and release.** Individual records, texts, identities and fitted personal weights stay with the source. All available group statistics are reportable under DC.

**7. Tables and code.** [TP181-TP10-unseen.json](../../../docs/exchange/r42/block-43/results/TP181-TP10-unseen.json) · [w39_week42_unseen_registration.json](../../../scripts/w39_week42_unseen_registration.json) · [w39_week42_unseen.py](../../../scripts/w39_week42_unseen.py) · [R42-TP181-E-TP10-features.md](../../../docs/exchange/r48/R42-TP181-E-TP10-features.md) · [Report builder](../../../scripts/r48_reports.py)
