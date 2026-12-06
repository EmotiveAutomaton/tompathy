# R41-TP141-talk · Do topics and tags each improve predictions of stable talk-page administrator status?

**1. Question and prediction.** Do topics and tags each improve predictions of stable talk-page administrator status? Compare speaker-held-out predictions against the registered margins and shuffles.

**2. Source and size.** Class P. ConvoKit Wikipedia Talk Pages, CC BY-SA 4.0. 190,368 messages from 2,948 speakers with stable status and at least 20 messages.

**3. Registered quantities.**

| Topics | Target | Increment | Gain | 95% lower | 95% upper | Margin | Shuffle passes | Shuffles | Disposition |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 32 | Admin flag | topics_add | 0.0472164 | 0.01810541 | 0.07888161 | 0.1542 | 0 | 200 | missed |
| 32 | Admin flag | extra_adds | -0.002454088 | -0.01841874 | 0.01242395 | 0.1431 | 0 | 200 | missed |

**4. Verdict.** **both increments missed.** Adding 32 topics to tags gained .0472 in held-out skill. Adding tags to topics changed skill by −.0025. Both fell short of their margins.

**5. Limit.** Status changed for 914 other eligible speakers, who were excluded. The outcome is a platform role. The TP158 talk-page simulation supplies the margins for this outcome.

**6. Withholding and release.** Individual records, texts, identities and fitted personal weights stay with the source. All available group statistics are reportable under DC.

**7. Tables and code.** [TP141-talk.json](../../../docs/exchange/r41/block-42/results/TP141-talk.json) · [w39_week41_topics.py](../../../scripts/w39_week41_topics.py) · [Report builder](../../../scripts/r48_reports.py)
