# R41-TP141-forum · Do tags and topics each improve predictions of forum authors’ award shares?

**1. Question and prediction.** Do tags and topics each improve predictions of forum authors’ award shares? Use writer-disjoint folds and the source-calibrated margins.

**2. Source and size.** Class P. ConvoKit Winning Arguments. 26,282 direct replies from 1,854 authors with at least five replies.

**3. Registered quantities.**

| Topics | Outcome | Increment | Gain | 95% lower | 95% upper | Margin | Shuffle passes | Shuffles | Disposition |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 32 | Award share | topics_add | -0.01845009 | -0.05501297 | 0.01709314 | 0.2435 | 0 | 200 | missed |
| 32 | Award share | extra_adds | 0.04716086 | 0.01295745 | 0.08313628 | 0.1539 | 0 | 200 | missed |

**4. Verdict.** **both increments missed.** At 32 topics, adding topics to tags changed skill by −.0185 and adding tags to topics by .0472.

**5. Limit.** Forum awards depend on the threads an author chose to enter. Tan et al. (2016) studied which forum replies received an award.

**6. Withholding and release.** Individual records, texts, identities and fitted personal weights stay with the source. All available group statistics are reportable under DC.

**7. Tables and code.** [TP141-forum.json](../../../docs/exchange/r41/block-37/results/TP141-forum.json) · [w39_week41_topics.py](../../../scripts/w39_week41_topics.py) · [Report builder](../../../scripts/r48_reports.py)
