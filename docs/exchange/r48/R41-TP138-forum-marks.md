# R41-TP138-forum-marks · Does thread-level competence gain identify which reply stood out?

**1. Question and prediction.** Does thread-level competence gain identify which reply stood out? Use the registered Q74 reply marks and original award cohort.

**2. Source and size.** Class P. ConvoKit Winning Arguments, direct replies and attributed opener awards. 48,669 eligible replies, 17,497 authors, 3,051 threads and 2,984 awards.

**3. Registered quantities.**

| Contrast | Estimate | 95% lower | 95% upper | Shuffle passes | Shuffles |
| --- | --- | --- | --- | --- | --- |
| relative_minus_raw | -0.0001887281 | -0.0004886142 | 0.0001130596 | 3 | 200 |
| rank_minus_raw | -0.0001941994 | -0.0004811753 | 0.0001013623 | 0 | 200 |

**4. Verdict.** **individual comparison uninformative.** The thread-average mark has zero within-thread variation by construction.

**5. Limit.** Each reply receives the proportion of all valid Q74 answers in its thread marked competence gain. This predictor is constant within a thread. Its centred value is mathematically zero, so the computed contrast cannot test whether an individual stands out. Tan et al. (2016) studied successful replies in this forum.

**6. Withholding and release.** Individual records, texts, identities and fitted personal weights stay with the source. All available group statistics are reportable under DC.

**7. Tables and code.** [TP138-forum-marks.json](../../../docs/exchange/r41/block-28/results/TP138-forum-marks.json) · [w39_week41_forum_marks.py](../../../scripts/w39_week41_forum_marks.py) · [Report builder](../../../scripts/r48_reports.py)
