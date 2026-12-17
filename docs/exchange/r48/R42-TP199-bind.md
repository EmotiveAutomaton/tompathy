# R42-TP199-bind · Which eligible replies have saved readings and a usable message order?

**1. Question and prediction.** Which eligible replies have saved readings and a usable message order? Bind the existing TP79 evaluation half. Count coverage, role combinations and the overall answer rate separately.

**2. Source and size.** Class P. Wikipedia talk-page corpus, CC BY-SA 4.0. The incoming message is the reply directed at the author of its parent. 391,294 messages and 90,905 eligible directed edges in the evaluation half.

**3. Registered quantities.**

| Count | Definition | Rows |
| --- | --- | --- |
| Incoming messages with eight valid fields | Q80 or Q81 | 46689 |
| Incoming messages with saved need tags | Q61 verified against Q33 | 90905 |
| Sender and addressee | Other to other | 46696 |
| Sender and addressee | Other to administrator | 15424 |
| Sender and addressee | Administrator to other | 21318 |
| Sender and addressee | Administrator to administrator | 7467 |
| Direct answer by the addressee | All eligible edges | 27126 |
| Order within conversation | timestamp on source messages | 391294 |

**4. Verdict.** **description.** All eligible edges have saved need tags. Complete appraisal fields cover 46,689. The addressee answered 27,126 of 90,905 incoming messages (29.84%).

**5. Limit.** An answer is a direct eligible child from the original addressee. A recorded timestamp does not guarantee a unique order for simultaneous messages. Coverage alone says nothing about what predicts an answer. TP79 fixed the directed edge definition, the conversation split and the rules excluding empty endpoints and self-replies.

**6. Withholding and release.** Individual records, texts, identities and fitted personal weights stay with the source. All available group statistics are reportable under DC.

**7. Tables and code.** [TP199-bind.json](../../../docs/exchange/r42/block-109/results/TP199-bind.json) · [TOMPATHY_0.3_ENGINE_INTERRUPT_2026-12-16.md](../../../TOMPATHY_0.3_ENGINE_INTERRUPT_2026-12-16.md) · [binding-receipts.json](../../../docs/exchange/r42/block-109/binding-receipts.json) · [TP79.md](../../../docs/exchange/r48/TP79.md) · [Report builder](../../../scripts/r48_reports.py)
