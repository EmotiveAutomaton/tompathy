# R41-TP158-TP141-events · What topic and tag gains can be detected at this source’s size?

**1. Question and prediction.** What topic and tag gains can be detected at this source’s size? Use the bundle’s planted worlds and require five passes in six repetitions at the smallest qualifying size.

**2. Source and size.** Class P. Crowd-enVENT recalled events source shape. 2,379 writers and 6,600 texts in the source. All calibration data are synthetic.

**3. Registered quantities.**

| Topics | World | Planted size | Trials | Topic passes | Tag passes | Median topic gain | Median tag gain |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 16 | TOPICS | 0.1 | 6 | 0 | 0 | 0.0212 | -0.0098 |
| 16 | TOPICS | 0.2 | 6 | 3 | 0 | 0.0872 | -0.0109 |
| 16 | TOPICS | 0.3 | 6 | 6 | 0 | 0.1705 | -0.0139 |
| 16 | TAGS | 0.1 | 6 | 0 | 1 | -0.0003 | 0.0330 |
| 16 | TAGS | 0.2 | 6 | 0 | 5 | -0.0092 | 0.1438 |
| 16 | TAGS | 0.3 | 6 | 0 | 6 | -0.0086 | 0.2351 |
| 16 | BOTH | 0.1 | 6 | 0 | 0 | 0.0134 | 0.0160 |
| 16 | BOTH | 0.2 | 6 | 0 | 0 | 0.0162 | 0.0532 |
| 16 | BOTH | 0.3 | 6 | 0 | 4 | 0.0305 | 0.0935 |
| 16 | SAME | 0.1 | 6 | 0 | 0 | -0.0140 | 0.0259 |
| 16 | SAME | 0.2 | 6 | 0 | 0 | -0.0088 | 0.0356 |
| 16 | SAME | 0.3 | 6 | 0 | 2 | -0.0053 | 0.0607 |
| 16 | SHARE | 0 | 6 | 1 | 0 | -0.0018 | 0.0265 |
| 16 | SHARE | 0.1 | 6 | 1 | 0 | -0.0003 | -0.0069 |
| 16 | SHARE | 0.2 | 6 | 0 | 0 | -0.0029 | 0.0039 |
| 16 | SHARE | 0.3 | 6 | 0 | 0 | 0.0064 | 0.0016 |
| 16 | NONE | 0 | 6 | 0 | 0 | -0.0002 | -0.0143 |
| 32 | TOPICS | 0.1 | 6 | 0 | 0 | 0.0344 | -0.0070 |
| 32 | TOPICS | 0.2 | 6 | 4 | 0 | 0.1002 | -0.0097 |
| 32 | TOPICS | 0.3 | 6 | 6 | 0 | 0.1834 | -0.0123 |
| 32 | TAGS | 0.1 | 6 | 0 | 2 | -0.0081 | 0.0300 |
| 32 | TAGS | 0.2 | 6 | 0 | 6 | -0.0141 | 0.1269 |
| 32 | TAGS | 0.3 | 6 | 0 | 6 | -0.0201 | 0.2285 |
| 32 | BOTH | 0.1 | 6 | 0 | 0 | 0.0042 | 0.0092 |
| 32 | BOTH | 0.2 | 6 | 0 | 1 | 0.0123 | 0.0510 |
| 32 | BOTH | 0.3 | 6 | 0 | 5 | 0.0334 | 0.0897 |
| 32 | SAME | 0.1 | 6 | 0 | 0 | -0.0280 | 0.0166 |
| 32 | SAME | 0.2 | 6 | 0 | 0 | -0.0146 | 0.0237 |
| 32 | SAME | 0.3 | 6 | 0 | 1 | -0.0139 | 0.0423 |
| 32 | SHARE | 0 | 6 | 0 | 0 | 0.0052 | 0.0159 |
| 32 | SHARE | 0.1 | 6 | 0 | 0 | -0.0067 | -0.0148 |
| 32 | SHARE | 0.2 | 6 | 0 | 0 | -0.0137 | -0.0161 |
| 32 | SHARE | 0.3 | 6 | 0 | 0 | 0.0071 | -0.0119 |
| 32 | NONE | 0 | 6 | 0 | 0 | 0.0088 | -0.0195 |

**4. Verdict.** **constructed calibration.** Each topic count has 17 registered world and effect-size combinations.

**5. Limit.** Only SHAPES was set to [(2379, 3, [16, 32])]. The fixed number of texts per simulated writer is the source mean rounded to the nearest integer. Six repetitions retain the script’s seed-by-shape-position rule. Fixed-length constructed histories approximate the observed distribution. A real-source fit is a separate result. Schwartz et al. (2013) compared open-vocabulary topics and fixed word categories for personality prediction.

**6. Withholding and release.** Individual records, texts, identities and fitted personal weights stay with the source. All available group statistics are reportable under DC.

**7. Tables and code.** [TP158-TP141-events.json](../../../docs/exchange/r41/block-13/results/TP158-TP141-events.json) · [w39_week41_worlds.py](../../../scripts/w39_week41_worlds.py) · [Report builder](../../../scripts/r48_reports.py)
