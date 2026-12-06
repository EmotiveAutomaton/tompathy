# R41-TP153-TP139-events-B · Do passing event-trait comparisons keep their sign in both writer halves?

**1. Question and prediction.** Do passing event-trait comparisons keep their sign in both writer halves? Repeat only the passing component comparisons on disjoint groups assigned by the hash of the writer key.

**2. Source and size.** Class P. Crowd-enVENT event reports, B readings. 6,600 events from 2,379 writers.

**3. Registered quantities.**

| Half | Writers | Events | Route | Comparison | Estimate | 95% lower | 95% upper | Shuffle passes | Draws | Disposition |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 0 | 1206 | 3388 | direct | pair_4 | 0.03580273 | -0.04170776 | 0.07852536 | 0 | 200 | undecided |
| 1 | 1173 | 3212 | direct | pair_4 | 0.07111779 | -0.00320517 | 0.1192914 | 0 | 200 | undecided |

**4. Verdict.** **hashed-writer replication.** 1 of 1 tested comparisons had the same sign in both halves.

**5. Limit.** Only individual comparisons that passed in the original cohort enter this follow-up. Both pooled diagonal tests missed. The original event panel and its separate rotated-head reference govern the pooled interpretation.

**6. Withholding and release.** Individual records, texts, identities and fitted personal weights stay with the source. All available group statistics are reportable under DC.

**7. Tables and code.** [TP153-TP139-events-B.json](../../../docs/exchange/r41/block-39/results/TP153-TP139-events-B.json) · [w39_week41_traits.py](../../../scripts/w39_week41_traits.py) · [Report builder](../../../scripts/r48_reports.py)
