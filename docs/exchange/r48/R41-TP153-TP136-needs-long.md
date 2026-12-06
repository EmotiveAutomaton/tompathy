# R41-TP153-TP136-needs-long · Do both uncapped need-history gains hold in separate writer halves?

**1. Question and prediction.** Do both uncapped need-history gains hold in separate writer halves? Split the original writer keys by their fixed hash and recompute the comparison pool within each half.

**2. Source and size.** Class P. Open Blog Authorship Corpus, Q45 and Q76 reader B marks. 420 writers and 128,833 eligible openings across both halves.

**3. Registered quantities.**

| Half | Writers | Openings | Comparison | Gain | 95% lower | 95% upper | Shuffle passes | Shuffles | Disposition |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 0 | 215 | 63733 | own_beats_community | 0.3939232 | 0.3408676 | 0.4468536 | 0 | 200 | met |
| 0 | 215 | 63733 | own_beats_stranger | 0.8072023 | 0.7762543 | 0.8394449 | 3 | 200 | met |
| 1 | 205 | 65100 | own_beats_community | 0.4020733 | 0.342122 | 0.4680349 | 0 | 200 | met |
| 1 | 205 | 65100 | own_beats_stranger | 0.8014637 | 0.7733367 | 0.8304066 | 7 | 200 | met |

**4. Verdict.** **replication in disjoint writers.** 4 of four writer-half comparisons cleared their original margins.

**5. Limit.** Low bit of SHA-256 of the decimal parent person key in the fixed Q24 roster. Both comparison pools are recomputed within each half. The original full-history estimates are in TP136-needs-long.

**6. Withholding and release.** Individual records, texts, identities and fitted personal weights stay with the source. All available group statistics are reportable under DC.

**7. Tables and code.** [TP153-TP136-needs-long.json](../../../docs/exchange/r41/block-48/results/TP153-TP136-needs-long.json) · [w39_week41_setpoint.py](../../../scripts/w39_week41_setpoint.py) · [Report builder](../../../scripts/r48_reports.py)
