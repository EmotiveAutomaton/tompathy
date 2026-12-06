# R41-TP153-TP154-TP136-needs-W · Does the earlier-writing forecast replicate in each writer half?

**1. Question and prediction.** Does the earlier-writing forecast replicate in each writer half? Repeat both comparisons among each half’s own writers and active contemporaries.

**2. Source and size.** Class P. Open Blog Authorship Corpus, with the same parent panel. 454 eligible writers in two disjoint groups.

**3. Registered quantities.**

| Half | Writers | Openings | Comparison | Gain | 95% lower | 95% upper | Shuffle passes | Shuffles | Operator verdict |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 0 | 238 | 42572 | own_minus_stranger | 0.7784948 | 0.7499425 | 0.8087588 | 0 | 200 | met |
| 0 | 238 | 42572 | own_minus_community | 0.3650709 | 0.3079968 | 0.4247446 | 0 | 200 | met |
| 1 | 216 | 38734 | own_minus_stranger | 0.7131388 | 0.6850881 | 0.7417218 | 0 | 200 | met |
| 1 | 216 | 38734 | own_minus_community | 0.3363505 | 0.2817577 | 0.3991633 | 0 | 200 | met |

**4. Verdict.** **same direction in both halves.** Own-history gains against strangers were 0.7785 and 0.7131. Against each half’s dated community they were 0.3651 and 0.3364.

**5. Limit.** Low bit of SHA-256 of the decimal parent person key in the fixed Q24 roster. Both comparison pools are recomputed within each half. These groups come from the same source and sampling window. The original ten-opening comparison is the parent.

**6. Withholding and release.** Individual records, texts, identities and fitted personal weights stay with the source. All available group statistics are reportable under DC.

**7. Tables and code.** [TP153-TP154-TP136-needs-W.json](../../../docs/exchange/r41/block-34/results/TP153-TP154-TP136-needs-W.json) · [w39_week41_setpoint.py](../../../scripts/w39_week41_setpoint.py) · [Report builder](../../../scripts/r48_reports.py)
