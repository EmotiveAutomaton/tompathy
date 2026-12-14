# R42-TP175-event · Do need tags improve predictions of ISEAR ratings beyond feeling and emotional channels?

**1. Question and prediction.** Do need tags improve predictions of ISEAR ratings beyond feeling and emotional channels? Add 17 need readings to the feeling and channel blocks in five respondent-disjoint folds. Use 200 rotated heads, 2,000 paired person draws and 200 shuffles. Compare the mean gain with zero, .010 and the rotation band.

**2. Source and size.** Class P. ISEAR. The ratings are the source variables PLEA, EXPC, INTS and, for the five-score analysis, two CAUS indicators. 7,666 events and 1,096 people. Five have incomplete feeling sets. Counts for each outcome are in the linked table.

**3. Registered quantities.**

| Panel | Step | People | Rows | Mean gain | Lower 95% | Upper 95% | Band low | Band high | Above band | Shuffle passes / 200 | Word |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| all | need_after_all | 1096 | 7666 | 0.02428484 | 0.01923476 | 0.02933502 | 0.005954732 | 0.01851447 | True | 0 | met |

**4. Verdict.** **met.** Whole sample mean gain 0.02428 (95% interval 0.01923 to 0.02934), above the rotation band [0.00595, 0.01851].

**5. Limit.** Two of the five outcomes are indicators derived from one cause question. The registered rule concerns the five-score mean, not each score individually. TP161 found an event-level gain on recalled events. The five-outcome simulation recovered a planted coefficient of .05 in 19 of 20 panels.

**6. Withholding and release.** Individual records, texts, identities and fitted personal weights stay with the source. All available group statistics are reportable under DC.

**7. Tables and code.** [TP175-event.json](../../../docs/exchange/r42/block-40/results/TP175-event.json) · [w39_week42_topup_isear.py](../../../scripts/w39_week42_topup_isear.py) · [R42-TP175-cal.md](../../../docs/exchange/r48/R42-TP175-cal.md) · [TP175-event-scores.csv](../../../docs/exchange/r42/block-40/tables/TP175-event-scores.csv) · [Report builder](../../../scripts/r48_reports.py)
