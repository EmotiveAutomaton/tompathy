# R42-TP175-respondent · Do need tags improve predictions of ISEAR ratings beyond feeling and emotional channels?

**1. Question and prediction.** Do need tags improve predictions of ISEAR ratings beyond feeling and emotional channels? Average within person and use the original respondent control steps. Add 17 need readings to the feeling and channel blocks in five respondent-disjoint folds. Use 200 rotated heads, 2,000 paired person draws and 200 shuffles. Compare the mean gain with zero, .010 and the rotation band.

**2. Source and size.** Class P. ISEAR. The ratings are the source variables PLEA, EXPC, INTS and, for the five-score analysis, two CAUS indicators. 7,666 events and 1,096 people. Five have incomplete feeling sets. Counts for each outcome are in the linked table.

**3. Registered quantities.**

| Panel | Step | People | Rows | Mean gain | Lower 95% | Upper 95% | Band low | Band high | Above band | Shuffle passes / 200 | Word |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| all | channel_after_need | 1096 | 1096 | 0.004559914 | -0.00985516 | 0.01908474 | unavailable | unavailable | unavailable | 0 | descriptive |
| all | channel_first | 1096 | 1096 | 0.1276888 | 0.08629524 | 0.1699738 | unavailable | unavailable | unavailable | 80 | descriptive |
| all | need_after_all | 1096 | 1096 | 0.06056114 | 0.0328768 | 0.08728301 | 0.008574345 | 0.06654568 | False | 0 | missed |
| all | need_first | 1096 | 1096 | 0.1836901 | 0.1430432 | 0.2246701 | 0.1038194 | 0.1846563 | False | 0 | descriptive |

**4. Verdict.** **descriptive.** Whole sample mean gain 0.06056 (95% interval 0.03288 to 0.08728), within or below the rotation band [0.00857, 0.06655].

**5. Limit.** Two of the five outcomes are indicators derived from one cause question. The registered rule concerns the five-score mean, not each score individually. Respondent means are descriptive. They do not test the event prediction. TP161 found an event-level gain on recalled events. The five-outcome simulation recovered a planted coefficient of .05 in 19 of 20 panels.

**6. Withholding and release.** Individual records, texts, identities and fitted personal weights stay with the source. All available group statistics are reportable under DC.

**7. Tables and code.** [TP175-respondent.json](../../../docs/exchange/r42/block-40/results/TP175-respondent.json) · [w39_week42_topup_isear.py](../../../scripts/w39_week42_topup_isear.py) · [R42-TP175-cal.md](../../../docs/exchange/r48/R42-TP175-cal.md) · [TP175-respondent-scores.csv](../../../docs/exchange/r42/block-40/tables/TP175-respondent-scores.csv) · [Report builder](../../../scripts/r48_reports.py)
