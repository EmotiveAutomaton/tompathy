# R41-TP153-TP152-talk · Do both dated talk-page forecast gains keep their direction in each speaker half?

**1. Question and prediction.** Do both dated talk-page forecast gains keep their direction in each speaker half? Low bit of SHA-256 of the original talk-page speaker key in UTF-8. Both comparison pools are recomputed within each half.

**2. Source and size.** Class P. ConvoKit Wikipedia Talk Pages, CC BY-SA 4.0. 351 speakers and 113,568 messages across two disjoint halves.

**3. Registered quantities.**

| Half | Speakers | Messages | Comparison | Gain | 95% lower | 95% upper | Margin | Shuffle passes | Shuffles |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 0 | 177 | 58364 | own_minus_stranger | 0.6432675 | 0.5905387 | 0.7027766 | 0.023 | 4 | 200 |
| 0 | 177 | 58364 | own_minus_community | 0.3319929 | 0.2550508 | 0.4284245 | 0.019 | 0 | 200 |
| 1 | 174 | 55204 | own_minus_stranger | 0.5840827 | 0.5359782 | 0.6320187 | 0.023 | 6 | 200 |
| 1 | 174 | 55204 | own_minus_community | 0.2585562 | 0.2184006 | 0.2999786 | 0.019 | 0 | 200 |

**4. Verdict.** **same direction in both halves.** The gain over the dated community was .3320 in 177 speakers and .2586 in the other 174.

**5. Limit.** Halves test the direction of the two original forecasts. Both full-sample gains fell inside the rotated-head bands. TP152-talk and its TP159 rotation reference use the whole sample.

**6. Withholding and release.** Individual records, texts, identities and fitted personal weights stay with the source. All available group statistics are reportable under DC.

**7. Tables and code.** [TP153-TP152-talk.json](../../../docs/exchange/r41/block-55/results/TP153-TP152-talk.json) · [w39_week41_public_histories.py](../../../scripts/w39_week41_public_histories.py) · [Report builder](../../../scripts/r48_reports.py)
