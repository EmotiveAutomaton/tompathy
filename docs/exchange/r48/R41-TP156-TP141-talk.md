# R41-TP156-TP141-talk · Do topic and tag forecasts beat mean log word count on this held-out panel?

**1. Question and prediction.** Do topic and tag forecasts beat mean log word count on this held-out panel? Reproduce the original forecast skills on the same writer folds and estimate each paired difference from the length baseline.

**2. Source and size.** Class P. ConvoKit Wikipedia Talk Pages, CC BY-SA 4.0. 2,948 people, 190,368 texts; 2,000 resamples of people with predictions fixed.

**3. Registered quantities.**

| Topics | Outcome | Reading | Original skill | Length skill | Gain | 95% lower | 95% upper |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 32 | Admin flag | topics | 0.1876102 | 0.0171731 | 0.1704371 | 0.1221254 | 0.2178331 |
| 32 | Admin flag | extra | 0.1379397 | 0.0171731 | 0.1207666 | 0.07381881 | 0.1673738 |
| 32 | Admin flag | both | 0.1851561 | 0.0171731 | 0.167983 | 0.1203422 | 0.2173659 |

**4. Verdict.** **paired baseline comparison.** Of 3 paired intervals, 3 favoured the reading, 0 favoured length and 0 included zero.

**5. Limit.** Mean log words per talk-page message. Count an empty message as one word for the logarithm. No paired reader-B valence is available. Only speakers with stable administrator status and at least 20 messages qualify. Intervals resample authors with their forecasts fixed. The TP158 talk-page simulation supplies the margins for this outcome.

**6. Withholding and release.** Individual records, texts, identities and fitted personal weights stay with the source. All available group statistics are reportable under DC.

**7. Tables and code.** [TP156-TP141-talk.json](../../../docs/exchange/r41/block-61/results/TP156-TP141-talk.json) · [w39_week41_plain.py](../../../scripts/w39_week41_plain.py) · [Report builder](../../../scripts/r48_reports.py)
