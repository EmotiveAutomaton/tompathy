# R41-TP155-TP141-talk · Do topics and tags each improve predictions of stable talk-page administrator status?

**1. Question and prediction.** Do topics and tags each improve predictions of stable talk-page administrator status? Compare speaker-held-out predictions against the registered margins and shuffles.

**2. Source and size.** Class P. ConvoKit Wikipedia Talk Pages, CC BY-SA 4.0. 190,368 messages from 2,948 speakers with stable status and at least 20 messages.

**3. Registered quantities.**

| Topics | Target | Increment | Gain | 95% lower | 95% upper | Margin | Shuffle passes | Shuffles | Disposition |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 16 | Admin flag | topics_add | 0.02919719 | 0.003234227 | 0.05770251 | 0.162 | 0 | 200 | descriptive |
| 16 | Admin flag | extra_adds | 0.002019624 | -0.01646041 | 0.01948668 | 0.1551 | 0 | 200 | descriptive |
| 8 | Admin flag | topics_add | 0.009917096 | -0.01070646 | 0.03255053 | 0.1597 | 0 | 200 | descriptive |
| 8 | Admin flag | extra_adds | 0.04335503 | 0.01800709 | 0.0670915 | 0.1662 | 0 | 200 | descriptive |

**4. Verdict.** **sensitivity description.** Both alternative topic counts are reported with their original margins.

**5. Limit.** Status changed for 914 other eligible speakers, who were excluded. The outcome is a platform role. The TP158 talk-page simulation supplies the margins for this outcome.

**6. Withholding and release.** Individual records, texts, identities and fitted personal weights stay with the source. All available group statistics are reportable under DC.

**7. Tables and code.** [TP155-TP141-talk.json](../../../docs/exchange/r41/block-42/results/TP155-TP141-talk.json) · [w39_week41_topics.py](../../../scripts/w39_week41_topics.py) · [Report builder](../../../scripts/r48_reports.py)
