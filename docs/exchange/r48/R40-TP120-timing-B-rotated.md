# R40-TP120-timing-B-rotated · Do a writer’s weights on need and timing transfer between her openings?

**1. Question and prediction.** Do a writer’s weights on need and timing transfer between her openings? The signed roster must clear both fits, retain at least half the gain, and beat the rotated band.

**2. Source and size.** Class P. Blog Authorship Corpus. 388 signed-roster writers. 74,259 valid B timing answers in the first 74,259 openings.

**3. Registered quantities.**

Readers agreed on both need and change for 13,298 of 30,000 valid pairs in the first 30,000 openings.

| Roster/channel/fit | Finite rotations | Rotated band |
| --- | --- | --- |
| signed/CARE/plain | 200 | [0.0006, 0.0060] |
| signed/CARE/topics | 200 | [0.0003, 0.0038] |
| signed/DISGUST/plain | 200 | [0.0005, 0.0056] |
| signed/DISGUST/topics | 200 | [0.0001, 0.0039] |
| signed/FEAR/plain | 200 | [0.0006, 0.0061] |
| signed/FEAR/topics | 200 | [0.0003, 0.0040] |
| signed/LUST/plain | 200 | [0.0005, 0.0051] |
| signed/LUST/topics | 200 | [0.0001, 0.0039] |
| signed/PLAY/plain | 200 | [0.0004, 0.0060] |
| signed/PLAY/topics | 200 | [0.0001, 0.0041] |
| signed/PRIDE/plain | 200 | [0.0001, 0.0051] |
| signed/PRIDE/topics | 200 | [-0.0000, 0.0039] |
| signed/RAGE/plain | 200 | [0.0006, 0.0051] |
| signed/RAGE/topics | 200 | [0.0002, 0.0038] |
| signed/SADNESS/plain | 200 | [0.0004, 0.0053] |
| signed/SADNESS/topics | 200 | [0.0001, 0.0037] |
| signed/SEEKING/plain | 200 | [0.0007, 0.0052] |
| signed/SEEKING/topics | 200 | [0.0003, 0.0034] |
| signed/SHAME/plain | 200 | [0.0006, 0.0059] |
| signed/SHAME/topics | 200 | [0.0001, 0.0040] |

| Channel | Plain gain | Topic-adjusted gain | Fraction retained | Own-weight rule | Topic-mix rule | Inside rotated band |
| --- | --- | --- | --- | --- | --- | --- |
| CARE | 0.0018 | 0.0012 | 0.6455 | no | no | yes |
| DISGUST | 0.0026 | 0.0020 | 0.7725 | no | no | yes |
| FEAR | 0.0081 | 0.0058 | 0.7200 | yes | no | no |
| LUST | 0.0023 | 0.0013 | 0.5855 | no | no | yes |
| PLAY | 0.0023 | 0.0010 | 0.4380 | no | yes | yes |
| PRIDE | 0.0019 | 0.0015 | 0.8105 | no | yes | yes |
| RAGE | 0.0031 | 0.0014 | 0.4350 | no | yes | yes |
| SADNESS | 0.0031 | 0.0019 | 0.6234 | no | no | yes |
| SEEKING | 0.0040 | 0.0024 | 0.6016 | no | no | yes |
| SHAME | 0.0018 | 0.0011 | 0.6079 | no | yes | yes |

**4. Verdict.** **component.** The author-count control reproduced. The interpretation uses the plain fit, the topic-adjusted fit and the rotated band together.

**5. Limit.** At most 200 openings per writer. A repeatable relationship with a channel reading can also reflect writing style. At 100 openings the simulated middling-spread weight recovery was .40 to .45, with a null upper bound of .06 to .07. At 200 it was .51 to .58, against .10 to .11. At the smaller size, 16% to 21% of fitted-weight variance reflected the writer.

**6. Withholding and release.** Individual records, texts, identities and fitted personal weights stay with the source. All available group statistics are reportable under DC.

**7. Tables and code.** [TP120-timing-B-rotated.json](../../../docs/exchange/r40/block-24/results/TP120-timing-B-rotated.json) · [w39_leg40.py](../../../scripts/w39_leg40.py) · [w39_leg40_slopes.py](../../../scripts/w39_leg40_slopes.py) · [TP120-timing-B.json](../../../docs/exchange/r40/block-24/results/TP120-timing-B.json) · [Report builder](../../../scripts/r48_reports.py)
