# R41-TP153-TP136-channels · Does the earlier-writing forecast replicate in each writer half?

**1. Question and prediction.** Does the earlier-writing forecast replicate in each writer half? Repeat both comparisons among each half’s own writers and active contemporaries.

**2. Source and size.** Class P. Open Blog Authorship Corpus, with the same parent panel. 520 eligible writers in two disjoint groups.

**3. Registered quantities.**

| Half | Writers | Openings | Comparison | Gain | 95% lower | 95% upper | Shuffle passes | Shuffles | Operator verdict |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 0 | 268 | 50862 | own_minus_stranger | 0.6502042 | 0.6281225 | 0.6737242 | 1 | 200 | met |
| 0 | 268 | 50862 | own_minus_community | 0.2968734 | 0.2659542 | 0.3266834 | 0 | 200 | met |
| 1 | 252 | 47841 | own_minus_stranger | 0.6517192 | 0.6239655 | 0.6802879 | 1 | 200 | met |
| 1 | 252 | 47841 | own_minus_community | 0.3060233 | 0.2633728 | 0.3503364 | 0 | 200 | met |

**4. Verdict.** **same direction in both halves.** Own-history gains against strangers were 0.6502 and 0.6517. Against each half’s dated community they were 0.2969 and 0.3060.

**5. Limit.** Low bit of SHA-256 of the decimal parent person key in the fixed Q24 roster. Both comparison pools are recomputed within each half. These groups come from the same source and sampling window. The original ten-opening comparison is the parent.

**6. Withholding and release.** Individual records, texts, identities and fitted personal weights stay with the source. All available group statistics are reportable under DC.

**7. Tables and code.** [TP153-TP136-channels.json](../../../docs/exchange/r41/block-33/results/TP153-TP136-channels.json) · [w39_week41_setpoint.py](../../../scripts/w39_week41_setpoint.py) · [Report builder](../../../scripts/r48_reports.py)
