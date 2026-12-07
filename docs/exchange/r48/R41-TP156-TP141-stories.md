# R41-TP156-TP141-stories · Do topic and tag forecasts beat mean log word count on this held-out panel?

**1. Question and prediction.** Do topic and tag forecasts beat mean log word count on this held-out panel? Reproduce the original forecast skills on the same writer folds and estimate each paired difference from the length baseline.

**2. Source and size.** Class P. Hippocorpus V3, recalled-only stories. Held release has no stated dataset licence; aggregate figures reported under R48. 2,589 people, 2,629 texts; 2,000 resamples of people with predictions fixed.

**3. Registered quantities.**

| Topics | Outcome | Reading | Original skill | Length skill | Gain | 95% lower | 95% upper |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 8 | Openness | topics | 0.02634637 | -0.01497415 | 0.04132053 | -0.01238244 | 0.09781432 |
| 8 | Openness | extra | 0.04775231 | -0.01497415 | 0.06272647 | 0.009248319 | 0.1201389 |
| 8 | Openness | both | 0.02868994 | -0.01497415 | 0.04366409 | -0.01097871 | 0.1019378 |
| 16 | Openness | topics | 0.03056346 | -0.01497415 | 0.04553762 | -0.007700112 | 0.1030908 |
| 16 | Openness | extra | 0.04775231 | -0.01497415 | 0.06272647 | 0.009248319 | 0.1201389 |
| 16 | Openness | both | 0.04788331 | -0.01497415 | 0.06285747 | 0.009263766 | 0.1202401 |

**4. Verdict.** **paired baseline comparison.** Of 6 paired intervals, 3 favoured the reading, 0 favoured length and 3 included zero.

**5. Limit.** Writer mean log words per whole recalled story. The original B story and sentence panels supply loss, change and need marks; no paired whole-story pleasantness and unpleasantness was recorded. Most writers contributed one recalled story. Both topic counts are descriptive. The same five writer folds and the same reported Openness scores are used for all comparisons. Source-shaped calibration is filed beside this result.

**6. Withholding and release.** Individual records, texts, identities and fitted personal weights stay with the source. All available group statistics are reportable under DC.

**7. Tables and code.** [TP156-TP141-stories.json](../../../docs/exchange/r41/block-62/results/TP156-TP141-stories.json) · [w39_week41_plain.py](../../../scripts/w39_week41_plain.py) · [Report builder](../../../scripts/r48_reports.py)
