# R40-TP129-partner · Whose negotiation language predicts how much the other participant liked them?

**1. Question and prediction.** Whose negotiation language predicts how much the other participant liked them? Compare the speaker’s mean reading with their partner’s liking after adjusting that rating for the partner’s own points.

**2. Source and size.** Class P. CaSiNo, Chawla et al. (2021), CC BY 4.0. 11,919 ordinary turns from 2,060 dialogue roles in 1,030 negotiations.

**3. Registered quantities.**

| Speaker reading | Roles | Correlation | 95% dialogue interval | Rotation band | Call |
| --- | --- | --- | --- | --- | --- |
| acceptance | 2060 | -0.0218 | [-0.0633, 0.0249] | [-0.1263, 0.1229] | missed |
| Body | 2060 | 0.0006 | [-0.0461, 0.0464] | [-0.1271, 0.1313] | missed |
| CARE | 2060 | 0.0850 | [0.0429, 0.1271] | [-0.1078, 0.1361] | missed |
| Compassion | 2060 | 0.0562 | [0.0153, 0.0988] | [-0.1284, 0.1352] | missed |
| Competence | 2060 | 0.0846 | [0.0421, 0.1303] | [-0.1339, 0.1193] | undecided |
| DISGUST | 2060 | -0.0678 | [-0.1120, -0.0213] | [-0.1037, 0.1156] | missed |
| FEAR | 2060 | -0.1007 | [-0.1454, -0.0568] | [-0.1035, 0.1196] | missed |
| LUST | 2060 | 0.0098 | [-0.0340, 0.0549] | [-0.1294, 0.1452] | missed |
| Meaning | 2060 | -0.0588 | [-0.1042, -0.0146] | [-0.1161, 0.1177] | missed |
| PLAY | 2060 | 0.1634 | [0.1219, 0.2081] | [-0.1244, 0.1044] | met |
| PRIDE | 2060 | 0.0165 | [-0.0273, 0.0620] | [-0.1037, 0.0969] | missed |
| RAGE | 2060 | -0.1201 | [-0.1631, -0.0757] | [-0.0993, 0.1336] | missed |
| Respect | 2060 | 0.0022 | [-0.0426, 0.0458] | [-0.1137, 0.1453] | missed |
| SADNESS | 2060 | -0.0890 | [-0.1325, -0.0458] | [-0.1110, 0.1349] | missed |
| SEEKING | 2060 | 0.1254 | [0.0792, 0.1697] | [-0.1282, 0.1289] | undecided |
| SHAME | 2060 | -0.1188 | [-0.1646, -0.0751] | [-0.1064, 0.1046] | missed |

Points-adjustment slope 0.0869. Intervals use 2,000 whole-dialogue resamples. The comparison uses 200 rotations.

**4. Verdict.** **source-specific.** Readings meeting the registered comparison were PLAY.

**5. Limit.** A single negotiation with a stranger gives one rating. Released roles link people within a dialogue only; repeated people across dialogues cannot be clustered.

**6. Withholding and release.** Individual records, texts, identities and fitted personal weights stay with the source. All available group statistics are reportable under DC.

**7. Tables and code.** [TP129-partner.json](../../../docs/exchange/r40/block-07/results/TP129-partner.json) · [w39_leg40.py](../../../scripts/w39_leg40.py) · [w39_leg40_partner.py](../../../scripts/w39_leg40_partner.py) · [Report builder](../../../scripts/r48_reports.py)
