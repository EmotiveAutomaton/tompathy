# R41-TP141-negotiation · Do topics and tags add information about the reported ratings?

**1. Question and prediction.** Do topics and tags add information about the reported ratings? Compare adding each feature group to the other.

**2. Source and size.** Class P. CaSiNo negotiations, using the opposite role’s liking and satisfaction. 11,919 turns, 1,030 dialogues and 2,060 dialogue-local roles. Distinct people unknown.

**3. Registered quantities.**

| Topics | Rating | Increment | Estimate | 95% lower | 95% upper | Shuffle passes | Shuffles |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 32 | Partner's liking | both_minus_extra | 0.0341631 | 0.003671775 | 0.06298866 | 0 | 200 |
| 32 | Partner's liking | both_minus_topics | 0.01426706 | -0.01082894 | 0.04093164 | 0 | 200 |
| 32 | Partner's satisfaction | both_minus_extra | 0.0006109146 | -0.02922834 | 0.02959823 | 0 | 200 |
| 32 | Partner's satisfaction | both_minus_topics | -0.01374023 | -0.04042616 | 0.01147925 | 0 | 200 |

**4. Verdict.** **descriptive.** 4 increments were estimated at 32 topics.

**5. Limit.** The release supplies dialogue-local roles. The number of distinct people is unknown. Both partners can occur in different folds, so these estimates are descriptive and do not establish generalization to new people or bargains. The source-shaped calibration is filed beside these estimates.

**6. Withholding and release.** Individual records, texts, identities and fitted personal weights stay with the source. All available group statistics are reportable under DC.

**7. Tables and code.** [TP141-negotiation.json](../../../docs/exchange/r41/block-29/results/TP141-negotiation.json) · [w39_week41_topics.py](../../../scripts/w39_week41_topics.py) · [Report builder](../../../scripts/r48_reports.py)
