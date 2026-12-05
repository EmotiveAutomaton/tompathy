# R41-TP158-TP141-waves · What topic and tag gains can be detected at this source’s size?

**1. Question and prediction.** What topic and tag gains can be detected at this source’s size? Use the bundle’s planted worlds and require five passes in six repetitions at the smallest qualifying size.

**2. Source and size.** Class P. Worry Waves source shape. 1,152 writers and 7,299 texts in the source. All calibration data are synthetic.

**3. Registered quantities.**

| Topics | World | Planted size | Trials | Topic passes | Tag passes | Median topic gain | Median tag gain |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 16 | TOPICS | 0.1 | 6 | 0 | 0 | 0.0292 | 0.0027 |
| 16 | TOPICS | 0.2 | 6 | 2 | 0 | 0.0924 | -0.0166 |
| 16 | TOPICS | 0.3 | 6 | 5 | 0 | 0.1521 | -0.0227 |
| 16 | TAGS | 0.1 | 6 | 0 | 0 | -0.0217 | 0.0745 |
| 16 | TAGS | 0.2 | 6 | 0 | 2 | -0.0085 | 0.1043 |
| 16 | TAGS | 0.3 | 6 | 0 | 6 | -0.0173 | 0.2280 |
| 16 | BOTH | 0.1 | 6 | 0 | 0 | 0.0256 | 0.0047 |
| 16 | BOTH | 0.2 | 6 | 0 | 1 | 0.0189 | 0.0603 |
| 16 | BOTH | 0.3 | 6 | 0 | 0 | 0.0353 | 0.0735 |
| 16 | SAME | 0.1 | 6 | 0 | 0 | -0.0021 | 0.0013 |
| 16 | SAME | 0.2 | 6 | 0 | 0 | -0.0134 | 0.0070 |
| 16 | SAME | 0.3 | 6 | 0 | 0 | -0.0103 | 0.0357 |
| 16 | SHARE | 0 | 6 | 0 | 0 | 0.0008 | 0.0184 |
| 16 | SHARE | 0.1 | 6 | 0 | 0 | -0.0106 | -0.0161 |
| 16 | SHARE | 0.2 | 6 | 0 | 0 | -0.0010 | -0.0116 |
| 16 | SHARE | 0.3 | 6 | 0 | 0 | -0.0077 | 0.0058 |
| 16 | NONE | 0 | 6 | 0 | 0 | 0.0061 | 0.0030 |
| 32 | TOPICS | 0.1 | 6 | 0 | 0 | 0.0262 | -0.0093 |
| 32 | TOPICS | 0.2 | 6 | 1 | 0 | 0.0923 | -0.0165 |
| 32 | TOPICS | 0.3 | 6 | 5 | 0 | 0.1766 | -0.0089 |
| 32 | TAGS | 0.1 | 6 | 0 | 0 | -0.0051 | 0.0563 |
| 32 | TAGS | 0.2 | 6 | 0 | 2 | -0.0269 | 0.0916 |
| 32 | TAGS | 0.3 | 6 | 0 | 5 | -0.0399 | 0.1990 |
| 32 | BOTH | 0.1 | 6 | 0 | 0 | 0.0153 | 0.0157 |
| 32 | BOTH | 0.2 | 6 | 0 | 0 | 0.0203 | 0.0577 |
| 32 | BOTH | 0.3 | 6 | 0 | 0 | 0.0246 | 0.0696 |
| 32 | SAME | 0.1 | 6 | 0 | 0 | 0.0026 | 0.0137 |
| 32 | SAME | 0.2 | 6 | 0 | 0 | -0.0276 | 0.0212 |
| 32 | SAME | 0.3 | 6 | 0 | 0 | -0.0147 | 0.0235 |
| 32 | SHARE | 0 | 6 | 0 | 0 | -0.0207 | -0.0139 |
| 32 | SHARE | 0.1 | 6 | 0 | 0 | -0.0140 | -0.0158 |
| 32 | SHARE | 0.2 | 6 | 0 | 0 | -0.0197 | -0.0232 |
| 32 | SHARE | 0.3 | 6 | 0 | 0 | -0.0160 | -0.0141 |
| 32 | NONE | 0 | 6 | 0 | 0 | 0.0161 | -0.0145 |

**4. Verdict.** **constructed calibration.** Each topic count has 17 registered world and effect-size combinations.

**5. Limit.** Only SHAPES was set to [(1152, 6, [16, 32])]. The fixed number of texts per simulated writer is the source mean rounded to the nearest integer. Six repetitions retain the script’s seed-by-shape-position rule. Fixed-length constructed histories approximate the observed distribution. A real-source fit is a separate result. Schwartz et al. (2013) compared open-vocabulary topics and fixed word categories for personality prediction.

**6. Withholding and release.** Individual records, texts, identities and fitted personal weights stay with the source. All available group statistics are reportable under DC.

**7. Tables and code.** [TP158-TP141-waves.json](../../../docs/exchange/r41/block-13/results/TP158-TP141-waves.json) · [w39_week41_worlds.py](../../../scripts/w39_week41_worlds.py) · [Report builder](../../../scripts/r48_reports.py)
