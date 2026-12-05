# R41-TP158-TP141-stories · Which topic and tag increments can be recovered at the recalled-story sample size?

**1. Question and prediction.** Which topic and tag increments can be recovered at the recalled-story sample size? Apply the supplied worlds at both topic counts.

**2. Source and size.** Class P. Synthetic data sized to the recalled-story roster. 2,589 writers and 2,629 observed stories supplied the target shape. Each condition used six simulations.

**3. Registered quantities.**

| shape | k | source | size | N_REP | ta_met | ea_met | med_bme | med_bmt |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 2589x1 | 8 | TOPICS | 0.1 | 6 | 0.0000 | 0.0000 | 0.0057 | -0.0099 |
| 2589x1 | 8 | TOPICS | 0.2 | 6 | 0.1667 | 0.0000 | 0.0309 | -0.0144 |
| 2589x1 | 8 | TOPICS | 0.3 | 6 | 0.3333 | 0.0000 | 0.0601 | -0.0264 |
| 2589x1 | 8 | TAGS | 0.1 | 6 | 0.0000 | 0.1667 | -0.0114 | 0.0677 |
| 2589x1 | 8 | TAGS | 0.2 | 6 | 0.0000 | 1.0000 | -0.0065 | 0.1542 |
| 2589x1 | 8 | TAGS | 0.3 | 6 | 0.0000 | 1.0000 | -0.0043 | 0.2080 |
| 2589x1 | 8 | BOTH | 0.1 | 6 | 0.0000 | 0.1667 | -0.0092 | 0.0465 |
| 2589x1 | 8 | BOTH | 0.2 | 6 | 0.0000 | 0.1667 | 0.0017 | 0.0691 |
| 2589x1 | 8 | BOTH | 0.3 | 6 | 0.0000 | 0.6667 | 0.0082 | 0.1094 |
| 2589x1 | 8 | SAME | 0.1 | 6 | 0.0000 | 0.0000 | -0.0130 | 0.0472 |
| 2589x1 | 8 | SAME | 0.2 | 6 | 0.0000 | 0.6667 | -0.0057 | 0.1152 |
| 2589x1 | 8 | SAME | 0.3 | 6 | 0.0000 | 1.0000 | -0.0056 | 0.1580 |
| 2589x1 | 8 | SHARE | 0 | 6 | 0.0000 | 0.0000 | 0.0136 | -0.0176 |
| 2589x1 | 8 | SHARE | 0.1 | 6 | 0.0000 | 0.0000 | -0.0045 | 0.0075 |
| 2589x1 | 8 | SHARE | 0.2 | 6 | 0.0000 | 0.0000 | -0.0032 | 0.0271 |
| 2589x1 | 8 | SHARE | 0.3 | 6 | 0.0000 | 0.0000 | 0.0016 | 0.0398 |
| 2589x1 | 8 | NONE | 0 | 6 | 0.0000 | 0.0000 | 0.0025 | 0.0146 |
| 2589x1 | 16 | TOPICS | 0.1 | 6 | 0.0000 | 0.0000 | 0.0117 | 0.0008 |
| 2589x1 | 16 | TOPICS | 0.2 | 6 | 0.6667 | 0.0000 | 0.0742 | -0.0169 |
| 2589x1 | 16 | TOPICS | 0.3 | 6 | 1.0000 | 0.0000 | 0.0989 | -0.0230 |
| 2589x1 | 16 | TAGS | 0.1 | 6 | 0.0000 | 0.1667 | -0.0141 | 0.0591 |
| 2589x1 | 16 | TAGS | 0.2 | 6 | 0.0000 | 1.0000 | -0.0128 | 0.1443 |
| 2589x1 | 16 | TAGS | 0.3 | 6 | 0.0000 | 1.0000 | -0.0085 | 0.1965 |
| 2589x1 | 16 | BOTH | 0.1 | 6 | 0.0000 | 0.1667 | -0.0221 | 0.0363 |
| 2589x1 | 16 | BOTH | 0.2 | 6 | 0.0000 | 0.5000 | 0.0051 | 0.0532 |
| 2589x1 | 16 | BOTH | 0.3 | 6 | 0.0000 | 0.6667 | 0.0234 | 0.0878 |
| 2589x1 | 16 | SAME | 0.1 | 6 | 0.0000 | 0.0000 | -0.0116 | 0.0338 |
| 2589x1 | 16 | SAME | 0.2 | 6 | 0.0000 | 0.1667 | -0.0132 | 0.0741 |
| 2589x1 | 16 | SAME | 0.3 | 6 | 0.0000 | 0.8333 | -0.0083 | 0.1314 |
| 2589x1 | 16 | SHARE | 0 | 6 | 0.0000 | 0.0000 | 0.0171 | -0.0044 |
| 2589x1 | 16 | SHARE | 0.1 | 6 | 0.0000 | 0.0000 | -0.0002 | -0.0012 |
| 2589x1 | 16 | SHARE | 0.2 | 6 | 0.0000 | 0.0000 | 0.0065 | -0.0040 |
| 2589x1 | 16 | SHARE | 0.3 | 6 | 0.0000 | 0.0000 | 0.0072 | 0.0082 |
| 2589x1 | 16 | NONE | 0 | 6 | 0.0000 | 0.0000 | -0.0034 | 0.0145 |

**4. Verdict.** **constructed calibration.** The calibration covers eight and sixteen topics at one simulated text per writer.

**5. Limit.** Only SHAPES was set to [(2589, 1, [8, 16])]. The fixed number of texts per simulated writer is the source mean rounded to the nearest integer. Six repetitions retain the script’s seed-by-shape-position rule. The supplied reference uses constructed topic and additional-feature signals.

**6. Withholding and release.** Individual records, texts, identities and fitted personal weights stay with the source. All available group statistics are reportable under DC.

**7. Tables and code.** [TP158-TP141-stories.json](../../../docs/exchange/r41/block-25/results/TP158-TP141-stories.json) · [w39_week41_worlds.py](../../../scripts/w39_week41_worlds.py) · [Report builder](../../../scripts/r48_reports.py)
