# TP77-forum-sentences · How well do B and W agree across the full held-out forum sentence panel?

**1. Question and prediction.** How well do B and W agree across the full held-out forum sentence panel? Timing was predicted to be usable at kappa 0.60.

**2. Source and size.** Class P. GoEmotions held-out forum comments (Apache 2.0). 17,755 sentences from 10,048 author clusters, including 631 additional W answers.

**3. Registered quantities.**

| Field | Both valid | B only | W only | Neither | Kappa [95%] | Use |
| --- | --- | --- | --- | --- | --- | --- |
| change | 17755 | 0 | 0 | 0 | 0.5549644 [0.5350294, 0.5722901] | weak |
| when | 17755 | 0 | 0 | 0 | 0.5231858 [0.5046085, 0.5397559] | weak |
| whose | 17755 | 0 | 0 | 0 | 0.4641368 [0.4461591, 0.4806859] | weak |

| change (B rows / W columns) | no change | change |
| --- | --- | --- |
| no change | 14681 | 368 |
| change | 1365 | 1341 |

| when (B rows / W columns) | none | ahead | already | ongoing |
| --- | --- | --- | --- | --- |
| none | 14681 | 256 | 102 | 10 |
| ahead | 232 | 356 | 22 | 4 |
| already | 801 | 32 | 739 | 1 |
| ongoing | 332 | 31 | 105 | 51 |

| whose (B rows / W columns) | nobody | writer | someone_else |
| --- | --- | --- | --- |
| nobody | 14681 | 122 | 246 |
| writer | 243 | 172 | 5 |
| someone_else | 1122 | 410 | 754 |

**4. Verdict.** **weak.** Timing kappa 0.5231858 [0.5046085, 0.5397559].

**5. Limit.**

Limit: Reader agreement measures consistency on these comments. B and W can share mistakes. The ISEAR source has no paired W arm.

**6. Withholding and release.** The prior prefix table is retained. All group counts are reported.

**7. Tables and code.** [readers-tp77-forum-sentences-2026-11.json](../../../engine/validation/readers-tp77-forum-sentences-2026-11.json) · [TP77-forum-sentences.md](../../../docs/exchange/result-sheets/TP77-forum-sentences.md) · [Report builder](../../../scripts/r48_reports.py)
