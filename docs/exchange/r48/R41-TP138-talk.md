# R41-TP138-talk · Does centring Competence within conversations improve prediction of administrator standing?

**1. Question and prediction.** Does centring Competence within conversations improve prediction of administrator standing? Compare each centred reading with its raw value using the registered .0016 margin.

**2. Source and size.** Class P. Wikipedia talk pages from ConvoKit’s Wikipedia Conversations Corpus, CC BY-SA 4.0. 384,716 nonblank messages in 125,140 conversations, from 36,917 speakers.

**3. Registered quantities.**

| Reading | Gain | 95% lower | 95% upper | Margin | Shuffle passes | Rotated lower | Rotated upper |
| --- | --- | --- | --- | --- | --- | --- | --- |
| curiosity | -2.151049e-05 | -0.000147507 | 0.0001009996 | 0.0016 | 0/200 | -0.002137131 | 0.0001042262 |
| taught | -0.0001016291 | -0.0001732911 | -2.591428e-05 | 0.0016 | 0/200 | -0.002059668 | 0.0001392917 |

**4. Verdict.** **descriptive.** Both centred readings had smaller skill than their raw readings. Both estimates were inside the rotation bands.

**5. Limit.** The administrative flag repeats for each speaker. All talk-page estimates are descriptive. Zell and Alicke (2010) documented the influence of local comparisons in self-evaluation. Here the comparison concerns messages and administrator standing.

**6. Withholding and release.** Individual records, texts, identities and fitted personal weights stay with the source. All available group statistics are reportable under DC.

**7. Tables and code.** [TP138-talk.json](../../../docs/exchange/r41/block-11/results/TP138-talk.json) · [w39_week41_talk.py](../../../scripts/w39_week41_talk.py) · [Report builder](../../../scripts/r48_reports.py)
