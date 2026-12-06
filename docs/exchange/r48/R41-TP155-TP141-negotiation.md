# R41-TP155-TP141-negotiation · Do topics and tags add information about the reported ratings?

**1. Question and prediction.** Do topics and tags add information about the reported ratings? Compare adding each feature group to the other.

**2. Source and size.** Class P. CaSiNo negotiations, using the opposite role’s liking and satisfaction. 11,919 turns, 1,030 dialogues and 2,060 dialogue-local roles. Distinct people unknown.

**3. Registered quantities.**

| Topics | Rating | Increment | Estimate | 95% lower | 95% upper | Shuffle passes | Shuffles |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 16 | Partner's liking | both_minus_extra | 0.01363262 | -0.009980993 | 0.03763343 | 0 | 200 |
| 16 | Partner's liking | both_minus_topics | 0.01979963 | -0.01061698 | 0.04880123 | 0 | 200 |
| 16 | Partner's satisfaction | both_minus_extra | -0.003125656 | -0.02642352 | 0.02054739 | 0 | 200 |
| 16 | Partner's satisfaction | both_minus_topics | -0.003714911 | -0.03305801 | 0.02477482 | 0 | 200 |
| 8 | Partner's liking | both_minus_extra | 0.02681236 | 0.008856424 | 0.04528773 | 0 | 200 |
| 8 | Partner's liking | both_minus_topics | 0.02699458 | -0.004613373 | 0.0594516 | 0 | 200 |
| 8 | Partner's satisfaction | both_minus_extra | 0.03358551 | 0.01353431 | 0.05379905 | 0 | 200 |
| 8 | Partner's satisfaction | both_minus_topics | 0.002812053 | -0.02784979 | 0.03193373 | 0 | 200 |

**4. Verdict.** **descriptive.** 8 increments were estimated at 16, 8 topics.

**5. Limit.** The release supplies dialogue-local roles. The number of distinct people is unknown. Both partners can occur in different folds, so these estimates are descriptive and do not establish generalization to new people or bargains. The source-shaped calibration is filed beside these estimates.

**6. Withholding and release.** Individual records, texts, identities and fitted personal weights stay with the source. All available group statistics are reportable under DC.

**7. Tables and code.** [TP155-TP141-negotiation.json](../../../docs/exchange/r41/block-29/results/TP155-TP141-negotiation.json) · [w39_week41_topics.py](../../../scripts/w39_week41_topics.py) · [Report builder](../../../scripts/r48_reports.py)
