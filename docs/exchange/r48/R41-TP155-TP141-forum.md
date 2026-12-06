# R41-TP155-TP141-forum · Do tags and topics each improve predictions of forum authors’ award shares?

**1. Question and prediction.** Do tags and topics each improve predictions of forum authors’ award shares? Use writer-disjoint folds and the source-calibrated margins.

**2. Source and size.** Class P. ConvoKit Winning Arguments. 26,282 direct replies from 1,854 authors with at least five replies.

**3. Registered quantities.**

| Topics | Outcome | Increment | Gain | 95% lower | 95% upper | Margin | Shuffle passes | Shuffles | Disposition |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 16 | Award share | topics_add | 0.0172262 | -0.009862576 | 0.04687558 | 0.2375 | 0 | 200 | descriptive |
| 16 | Award share | extra_adds | 0.04367167 | 0.001813586 | 0.0872592 | 0.1513 | 0 | 200 | descriptive |
| 8 | Award share | topics_add | 0.01378101 | -0.01049784 | 0.03876018 | 0.112 | 0 | 200 | descriptive |
| 8 | Award share | extra_adds | 0.06809274 | 0.01962617 | 0.1160401 | 0.1568 | 0 | 200 | descriptive |

**4. Verdict.** **sensitivity description.** Both alternative topic counts are filed.

**5. Limit.** Forum awards depend on the threads an author chose to enter. Tan et al. (2016) studied which forum replies received an award.

**6. Withholding and release.** Individual records, texts, identities and fitted personal weights stay with the source. All available group statistics are reportable under DC.

**7. Tables and code.** [TP155-TP141-forum.json](../../../docs/exchange/r41/block-37/results/TP155-TP141-forum.json) · [w39_week41_topics.py](../../../scripts/w39_week41_topics.py) · [Report builder](../../../scripts/r48_reports.py)
