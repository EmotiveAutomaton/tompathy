# R41-TP156-TP141-forum · Do topic and tag forecasts beat mean log word count on this held-out panel?

**1. Question and prediction.** Do topic and tag forecasts beat mean log word count on this held-out panel? Reproduce the original forecast skills on the same writer folds and estimate each paired difference from the length baseline.

**2. Source and size.** Class P. ConvoKit Winning Arguments, eligible direct replies. 1,854 people, 26,282 texts; 2,000 resamples of people with predictions fixed.

**3. Registered quantities.**

| Topics | Outcome | Reading | Original skill | Length skill | Gain | 95% lower | 95% upper |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 32 | Award share | topics | -0.005066702 | 0.3889492 | -0.3940159 | -0.4575245 | -0.3348367 |
| 32 | Award share | extra | 0.06054425 | 0.3889492 | -0.328405 | -0.3835801 | -0.2755457 |
| 32 | Award share | both | 0.04209416 | 0.3889492 | -0.3468551 | -0.4064564 | -0.292627 |

**4. Verdict.** **paired baseline comparison.** Of 3 paired intervals, 0 favoured the reading, 3 favoured length and 0 included zero.

**5. Limit.** Mean log words per direct reply. The saved paired reader panels scored argument strength and needs. They supply no pleasantness and unpleasantness pair for these replies. Forecasts predict an author's observed award share in threads that author chose. Intervals resample authors with their forecasts fixed. Tan et al. (2016) studied which forum replies received an award.

**6. Withholding and release.** Individual records, texts, identities and fitted personal weights stay with the source. All available group statistics are reportable under DC.

**7. Tables and code.** [TP156-TP141-forum.json](../../../docs/exchange/r41/block-59/results/TP156-TP141-forum.json) · [w39_week41_plain.py](../../../scripts/w39_week41_plain.py) · [Report builder](../../../scripts/r48_reports.py)
