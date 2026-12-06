# R41-TP153-TP136-topics · Does the earlier-writing forecast replicate in each writer half?

**1. Question and prediction.** Does the earlier-writing forecast replicate in each writer half? Repeat both comparisons among each half’s own writers and active contemporaries.

**2. Source and size.** Class P. Open Blog Authorship Corpus, with the same parent panel. 520 eligible writers in two disjoint groups.

**3. Registered quantities.**

| Half | Writers | Openings | Comparison | Gain | 95% lower | 95% upper | Shuffle passes | Shuffles | Operator verdict |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 0 | 268 | 50862 | own_minus_stranger | 0.7941007 | 0.7661122 | 0.8207852 | 0 | 200 | met |
| 0 | 268 | 50862 | own_minus_community | 0.3718267 | 0.3207576 | 0.4239527 | 0 | 200 | met |
| 1 | 252 | 47841 | own_minus_stranger | 0.7408826 | 0.7098372 | 0.7700616 | 0 | 200 | met |
| 1 | 252 | 47841 | own_minus_community | 0.3676777 | 0.3089585 | 0.4263231 | 0 | 200 | met |

**4. Verdict.** **same direction in both halves.** Own-history gains against strangers were 0.7941 and 0.7409. Against each half’s dated community they were 0.3718 and 0.3677.

**5. Limit.** Low bit of SHA-256 of the decimal parent person key in the fixed Q24 roster. Both comparison pools are recomputed within each half. These groups come from the same source and sampling window. The original ten-opening comparison is the parent.

**6. Withholding and release.** Individual records, texts, identities and fitted personal weights stay with the source. All available group statistics are reportable under DC.

**7. Tables and code.** [TP153-TP136-topics.json](../../../docs/exchange/r41/block-33/results/TP153-TP136-topics.json) · [w39_week41_setpoint.py](../../../scripts/w39_week41_setpoint.py) · [Report builder](../../../scripts/r48_reports.py)
