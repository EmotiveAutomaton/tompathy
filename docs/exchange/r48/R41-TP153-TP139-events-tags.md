# R41-TP153-TP139-events-tags · Do passing event-trait comparisons keep their sign in both writer halves?

**1. Question and prediction.** Do passing event-trait comparisons keep their sign in both writer halves? Repeat only the passing component comparisons on disjoint groups assigned by the hash of the writer key.

**2. Source and size.** Class P. Crowd-enVENT event reports, tags readings. 6,600 events from 2,379 writers.

**3. Registered quantities.**

| Half | Writers | Events | Route | Comparison | Estimate | 95% lower | 95% upper | Shuffle passes | Draws | Disposition |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 0 | 1206 | 3388 | direct | assignment | 0.04569045 | -0.08148441 | 0.1762361 | 2 | 200 | undecided |
| 0 | 1206 | 3388 | direct | pair_2 | 0.03736674 | -0.03149388 | 0.07951808 | 0 | 200 | undecided |
| 1 | 1173 | 3212 | direct | assignment | 0.208817 | 0.07776341 | 0.3359022 | 10 | 200 | met |
| 1 | 1173 | 3212 | direct | pair_2 | 0.04572409 | -0.01248586 | 0.09478863 | 0 | 200 | undecided |

**4. Verdict.** **hashed-writer replication.** 2 of 2 tested comparisons had the same sign in both halves.

**5. Limit.** Only individual comparisons that passed in the original cohort enter this follow-up. Both pooled diagonal tests missed. The original event panel and its separate rotated-head reference govern the pooled interpretation.

**6. Withholding and release.** Individual records, texts, identities and fitted personal weights stay with the source. All available group statistics are reportable under DC.

**7. Tables and code.** [TP153-TP139-events-tags.json](../../../docs/exchange/r41/block-39/results/TP153-TP139-events-tags.json) · [w39_week41_traits.py](../../../scripts/w39_week41_traits.py) · [Report builder](../../../scripts/r48_reports.py)
