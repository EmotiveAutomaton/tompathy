# R40-TP120-timing-agreed-all-rotated · Do a writer’s weights on need and timing transfer between her openings?

**1. Question and prediction.** Do a writer’s weights on need and timing transfer between her openings? The signed roster must clear both fits, retain at least half the gain, and beat the rotated band.

**2. Source and size.** Class P. Blog Authorship Corpus. 388 signed-roster writers. 74,259 valid B timing answers in the first 74,259 openings.

**3. Registered quantities.**

Readers agreed on both need and change for 13,298 of 30,000 valid pairs in the first 30,000 openings.

The TP120-timing-agreed-all restriction retains 22,835 openings and 388 writers. The number of writers with at least 100 signed observations falls to 1. Recovery at the smaller counts is unestablished.

| Roster/channel/fit | Finite rotations | Rotated band |
| --- | --- | --- |
| signed/CARE/plain | 200 | [-0.0293, 0.0347] |
| signed/CARE/topics | 200 | [-0.0317, 0.0340] |
| signed/DISGUST/plain | 200 | [-0.0272, 0.0382] |
| signed/DISGUST/topics | 200 | [-0.0282, 0.0376] |
| signed/FEAR/plain | 200 | [-0.0299, 0.0442] |
| signed/FEAR/topics | 200 | [-0.0330, 0.0400] |
| signed/LUST/plain | 200 | [-0.0304, 0.0520] |
| signed/LUST/topics | 200 | [-0.0319, 0.0435] |
| signed/PLAY/plain | 200 | [-0.0306, 0.0423] |
| signed/PLAY/topics | 200 | [-0.0334, 0.0336] |
| signed/PRIDE/plain | 200 | [-0.0230, 0.0441] |
| signed/PRIDE/topics | 200 | [-0.0307, 0.0384] |
| signed/RAGE/plain | 200 | [-0.0268, 0.0438] |
| signed/RAGE/topics | 200 | [-0.0265, 0.0331] |
| signed/SADNESS/plain | 200 | [-0.0239, 0.0447] |
| signed/SADNESS/topics | 200 | [-0.0240, 0.0375] |
| signed/SEEKING/plain | 200 | [-0.0291, 0.0517] |
| signed/SEEKING/topics | 200 | [-0.0249, 0.0370] |
| signed/SHAME/plain | 200 | [-0.0297, 0.0455] |
| signed/SHAME/topics | 200 | [-0.0251, 0.0511] |

| Channel | Plain gain | Topic-adjusted gain | Fraction retained | Own-weight rule | Topic-mix rule | Inside rotated band |
| --- | --- | --- | --- | --- | --- | --- |
| CARE | 0.0049 | 0.0035 | 0.7084 | no | no | yes |
| DISGUST | 0.0031 | -0.0090 | -2.9514 | no | no | yes |
| FEAR | 0.0125 | -0.0069 | -0.5541 | no | no | yes |
| LUST | 0.0140 | 0.0004 | 0.0283 | no | no | yes |
| PLAY | -0.0217 | -0.0182 | 0.8392 | no | no | yes |
| PRIDE | 0.0034 | 0.0049 | 1.4436 | no | no | yes |
| RAGE | -0.0187 | -0.0173 | 0.9245 | no | no | yes |
| SADNESS | -0.0338 | -0.0250 | 0.7406 | no | no | no |
| SEEKING | -0.0227 | -0.0332 | 1.4636 | no | no | no |
| SHAME | 0.0289 | 0.0231 | 0.8010 | no | no | yes |

An exactly reversed repeat correlation (r = −1) has an undefined Spearman–Brown correction. The supplied operator stopped before returning held-out skill on these draws. The counts below show where the registered held-out point was calculated separately with the same fitted weights, writer pairing and test halves. The calculation was checked against saved plain and topic-adjusted controls.

| Roster/channel/fit | Points recovered |
| --- | --- |
| signed/CARE/plain | 1 |
| signed/CARE/topics | 3 |
| signed/DISGUST/plain | 2 |
| signed/DISGUST/topics | 3 |
| signed/FEAR/plain | 3 |
| signed/FEAR/topics | 3 |
| signed/LUST/plain | 3 |
| signed/LUST/topics | 1 |
| signed/PLAY/plain | 4 |
| signed/PRIDE/plain | 1 |
| signed/RAGE/plain | 1 |
| signed/SADNESS/plain | 5 |
| signed/SADNESS/topics | 4 |
| signed/SEEKING/plain | 4 |
| signed/SEEKING/topics | 2 |
| signed/SHAME/plain | 1 |
| signed/SHAME/topics | 4 |

**4. Verdict.** **component.** The author-count control reproduced. The interpretation uses the plain fit, the topic-adjusted fit and the rotated band together.

**5. Limit.** At most 200 openings per writer. A repeatable relationship with a channel reading can also reflect writing style. At 100 openings the simulated middling-spread weight recovery was .40 to .45, with a null upper bound of .06 to .07. At 200 it was .51 to .58, against .10 to .11. At the smaller size, 16% to 21% of fitted-weight variance reflected the writer.

**6. Withholding and release.** Individual records, texts, identities and fitted personal weights stay with the source. All available group statistics are reportable under DC.

**7. Tables and code.** [TP120-timing-agreed-all-rotated.json](../../../docs/exchange/r40/block-33/results/TP120-timing-agreed-all-rotated.json) · [w39_leg40.py](../../../scripts/w39_leg40.py) · [w39_leg40_slopes.py](../../../scripts/w39_leg40_slopes.py) · [TP120-timing-agreed-all.json](../../../docs/exchange/r40/block-29/results/TP120-timing-agreed-all.json) · [Report builder](../../../scripts/r48_reports.py)
