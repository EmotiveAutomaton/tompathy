# R40-TP120-rotated · Do a writer’s own need weights transfer between her openings?

**1. Question and prediction.** Do a writer’s own need weights transfer between her openings? The signed roster must clear both fits, retain at least half the gain, and beat the rotated band.

**2. Source and size.** Class P. Blog Authorship Corpus. 388 writers in the signed roster and 852 in the descriptive roster.

**3. Registered quantities.**

Readers agreed on both need and change for 13,298 of 30,000 valid pairs in the first 30,000 openings.

| Roster/channel/fit | Finite rotations | Rotated band |
| --- | --- | --- |
| signed/CARE/plain | 200 | [0.0005, 0.0063] |
| signed/CARE/topics | 200 | [0.0001, 0.0036] |
| signed/DISGUST/plain | 200 | [0.0004, 0.0055] |
| signed/DISGUST/topics | 200 | [0.0000, 0.0041] |
| signed/FEAR/plain | 200 | [0.0005, 0.0060] |
| signed/FEAR/topics | 200 | [0.0002, 0.0041] |
| signed/LUST/plain | 200 | [0.0006, 0.0054] |
| signed/LUST/topics | 200 | [-0.0000, 0.0040] |
| signed/PLAY/plain | 200 | [0.0002, 0.0058] |
| signed/PLAY/topics | 200 | [0.0000, 0.0040] |
| signed/PRIDE/plain | 200 | [0.0002, 0.0048] |
| signed/PRIDE/topics | 200 | [-0.0001, 0.0039] |
| signed/RAGE/plain | 200 | [0.0006, 0.0052] |
| signed/RAGE/topics | 200 | [0.0002, 0.0036] |
| signed/SADNESS/plain | 200 | [0.0003, 0.0053] |
| signed/SADNESS/topics | 200 | [0.0000, 0.0038] |
| signed/SEEKING/plain | 200 | [0.0007, 0.0050] |
| signed/SEEKING/topics | 200 | [0.0002, 0.0032] |
| signed/SHAME/plain | 200 | [0.0005, 0.0055] |
| signed/SHAME/topics | 200 | [0.0001, 0.0040] |

| Channel | Plain gain | Topic-adjusted gain | Fraction retained | Own-weight rule | Topic-mix rule | Inside rotated band |
| --- | --- | --- | --- | --- | --- | --- |
| CARE | 0.0020 | 0.0013 | 0.6457 | no | no | yes |
| DISGUST | 0.0026 | 0.0022 | 0.8394 | no | no | yes |
| FEAR | 0.0086 | 0.0062 | 0.7175 | yes | no | no |
| LUST | 0.0024 | 0.0005 | 0.2286 | no | yes | yes |
| PLAY | 0.0025 | 0.0012 | 0.4845 | no | yes | yes |
| PRIDE | 0.0020 | 0.0014 | 0.6751 | no | yes | yes |
| RAGE | 0.0033 | 0.0015 | 0.4677 | no | yes | yes |
| SADNESS | 0.0032 | 0.0020 | 0.6462 | no | no | yes |
| SEEKING | 0.0037 | 0.0017 | 0.4661 | no | yes | yes |
| SHAME | 0.0018 | 0.0013 | 0.7438 | no | yes | yes |

**4. Verdict.** **component.** The author-count control reproduced. The interpretation uses the plain fit, the topic-adjusted fit and the rotated band together.

**5. Limit.** At most 200 openings per writer. A repeatable relationship with a channel reading can also reflect writing style. At 100 openings the simulated middling-spread weight recovery was .40 to .45, with a null upper bound of .06 to .07. At 200 it was .51 to .58, against .10 to .11. At the smaller size, 16% to 21% of fitted-weight variance reflected the writer.

**6. Withholding and release.** Individual records, texts, identities and fitted personal weights stay with the source. All available group statistics are reportable under DC.

**7. Tables and code.** [TP120-rotated.json](../../../docs/exchange/r40/block-04/results/TP120-rotated.json) · [w39_leg40.py](../../../scripts/w39_leg40.py) · [w39_leg40_slopes.py](../../../scripts/w39_leg40_slopes.py) · [TP120-first.json](../../../docs/exchange/r40/block-04/results/TP120-first.json) · [Report builder](../../../scripts/r48_reports.py)
