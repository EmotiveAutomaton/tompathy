# R41-TP153-TP136-needs · Does the earlier-writing forecast replicate in each writer half?

**1. Question and prediction.** Does the earlier-writing forecast replicate in each writer half? Repeat both comparisons among each half’s own writers and active contemporaries.

**2. Source and size.** Class P. Open Blog Authorship Corpus, with the same parent panel. 393 eligible writers in two disjoint groups.

**3. Registered quantities.**

| Half | Writers | Openings | Comparison | Gain | 95% lower | 95% upper | Shuffle passes | Shuffles | Operator verdict |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 0 | 203 | 35191 | own_minus_stranger | 0.8252974 | 0.7960265 | 0.853471 | 1 | 200 | met |
| 0 | 203 | 35191 | own_minus_community | 0.3875876 | 0.3386069 | 0.4351813 | 0 | 200 | met |
| 1 | 190 | 32737 | own_minus_stranger | 0.8086789 | 0.7782613 | 0.8376526 | 0 | 200 | met |
| 1 | 190 | 32737 | own_minus_community | 0.437451 | 0.3525041 | 0.5492986 | 0 | 200 | met |

**4. Verdict.** **same direction in both halves.** Own-history gains against strangers were 0.8253 and 0.8087. Against each half’s dated community they were 0.3876 and 0.4375.

**5. Limit.** Low bit of SHA-256 of the decimal parent person key in the fixed Q24 roster. Both comparison pools are recomputed within each half. These groups come from the same source and sampling window. The original ten-opening comparison is the parent.

**6. Withholding and release.** Individual records, texts, identities and fitted personal weights stay with the source. All available group statistics are reportable under DC.

**7. Tables and code.** [TP153-TP136-needs.json](../../../docs/exchange/r41/block-33/results/TP153-TP136-needs.json) · [w39_week41_setpoint.py](../../../scripts/w39_week41_setpoint.py) · [Report builder](../../../scripts/r48_reports.py)
