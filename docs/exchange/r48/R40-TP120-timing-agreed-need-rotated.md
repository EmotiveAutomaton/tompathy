# R40-TP120-timing-agreed-need-rotated · Do a writer’s weights on need and timing transfer between her openings?

**1. Question and prediction.** Do a writer’s weights on need and timing transfer between her openings? The signed roster must clear both fits, retain at least half the gain, and beat the rotated band.

**2. Source and size.** Class P. Blog Authorship Corpus. 388 signed-roster writers. 74,259 valid B timing answers in the first 74,259 openings.

**3. Registered quantities.**

Readers agreed on both need and change for 13,298 of 30,000 valid pairs in the first 30,000 openings.

The TP120-timing-agreed-need restriction retains 34,432 openings and 388 writers. The number of writers with at least 100 signed observations falls to 8. Recovery at the smaller counts is unestablished.

| Roster/channel/fit | Finite rotations | Rotated band |
| --- | --- | --- |
| signed/CARE/plain | 200 | [-0.0020, 0.0138] |
| signed/CARE/topics | 200 | [-0.0025, 0.0105] |
| signed/DISGUST/plain | 200 | [-0.0033, 0.0157] |
| signed/DISGUST/topics | 200 | [-0.0041, 0.0116] |
| signed/FEAR/plain | 200 | [-0.0032, 0.0137] |
| signed/FEAR/topics | 200 | [-0.0031, 0.0121] |
| signed/LUST/plain | 200 | [-0.0036, 0.0149] |
| signed/LUST/topics | 200 | [-0.0054, 0.0108] |
| signed/PLAY/plain | 200 | [-0.0033, 0.0118] |
| signed/PLAY/topics | 200 | [-0.0039, 0.0111] |
| signed/PRIDE/plain | 200 | [-0.0035, 0.0120] |
| signed/PRIDE/topics | 200 | [-0.0034, 0.0104] |
| signed/RAGE/plain | 200 | [-0.0034, 0.0112] |
| signed/RAGE/topics | 200 | [-0.0043, 0.0105] |
| signed/SADNESS/plain | 200 | [-0.0032, 0.0141] |
| signed/SADNESS/topics | 200 | [-0.0028, 0.0139] |
| signed/SEEKING/plain | 200 | [-0.0038, 0.0126] |
| signed/SEEKING/topics | 200 | [-0.0037, 0.0101] |
| signed/SHAME/plain | 200 | [-0.0023, 0.0140] |
| signed/SHAME/topics | 200 | [-0.0021, 0.0119] |

| Channel | Plain gain | Topic-adjusted gain | Fraction retained | Own-weight rule | Topic-mix rule | Inside rotated band |
| --- | --- | --- | --- | --- | --- | --- |
| CARE | 0.0025 | 0.0028 | 1.1267 | no | no | yes |
| DISGUST | 0.0046 | 0.0042 | 0.8964 | no | no | yes |
| FEAR | 0.0027 | 0.0044 | 1.6371 | no | no | yes |
| LUST | -0.0007 | 0.0001 | -0.1391 | no | no | yes |
| PLAY | -0.0035 | -0.0055 | 1.5867 | no | no | no |
| PRIDE | 0.0191 | 0.0138 | 0.7239 | yes | no | no |
| RAGE | 0.0069 | 0.0073 | 1.0519 | no | no | yes |
| SADNESS | 0.0027 | 0.0035 | 1.2820 | no | no | yes |
| SEEKING | 0.0010 | -0.0005 | -0.5362 | no | no | yes |
| SHAME | 0.0010 | -0.0004 | -0.4215 | no | no | yes |

An exactly reversed repeat correlation (r = −1) has an undefined Spearman–Brown correction. The supplied operator stopped before returning held-out skill on these draws. The counts below show where the registered held-out point was calculated separately with the same fitted weights, writer pairing and test halves. The calculation was checked against saved plain and topic-adjusted controls.

| Roster/channel/fit | Points recovered |
| --- | --- |
| signed/CARE/plain | 1 |
| signed/RAGE/topics | 1 |
| signed/SEEKING/plain | 1 |
| signed/SHAME/plain | 1 |

**4. Verdict.** **component.** The author-count control reproduced. The interpretation uses the plain fit, the topic-adjusted fit and the rotated band together.

**5. Limit.** At most 200 openings per writer. A repeatable relationship with a channel reading can also reflect writing style. At 100 openings the simulated middling-spread weight recovery was .40 to .45, with a null upper bound of .06 to .07. At 200 it was .51 to .58, against .10 to .11. At the smaller size, 16% to 21% of fitted-weight variance reflected the writer.

**6. Withholding and release.** Individual records, texts, identities and fitted personal weights stay with the source. All available group statistics are reportable under DC.

**7. Tables and code.** [TP120-timing-agreed-need-rotated.json](../../../docs/exchange/r40/block-33/results/TP120-timing-agreed-need-rotated.json) · [w39_leg40.py](../../../scripts/w39_leg40.py) · [w39_leg40_slopes.py](../../../scripts/w39_leg40_slopes.py) · [TP120-timing-agreed-need.json](../../../docs/exchange/r40/block-29/results/TP120-timing-agreed-need.json) · [Report builder](../../../scripts/r48_reports.py)
