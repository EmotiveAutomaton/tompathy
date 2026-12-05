# R41-TP144-gate · Do the two readers agree on the registered pilot distinctions?

**1. Question and prediction.** Do the two readers agree on the registered pilot distinctions? Test each registered field against the fixed .60 Cohen’s kappa threshold.

**2. Source and size.** Class P. Held Q54 pilot from EmpatheticDialogues (CC BY-NC research use) and Crowd-enVENT. 1,500 matched texts. All had valid answers from both readers.

**3. Registered quantities.**

| Field | Pairs | κ | Gate | Original order | B × W counts | Gate order | Gate counts |
| --- | --- | --- | --- | --- | --- | --- | --- |
| hurt_who | 1500 | 0.5416725 | missed | self, close, other, nobody | [[295, 9, 20, 62], [55, 115, 39, 39], [4, 1, 45, 16], [55, 13, 31, 701]] | other, close | [[1229, 23], [133, 115]] |

**4. Verdict.** **missed.** Hurt to someone close fell below the .60 gate (κ .54167). The registered expansion is closed.

**5. Limit.** Agreement measures consistency between these two readers. They can make the same mistake. Bostan, Kim and Klinger (2020) reported differences in agreement on experiencers and targets in news headlines.

**6. Withholding and release.** Individual records, texts, identities and fitted personal weights stay with the source. All available group statistics are reportable under DC.

**7. Tables and code.** [TP144-gate.json](../../../docs/exchange/r41/block-14/results/TP144-gate.json) · [w39_week41_agreement.py](../../../scripts/w39_week41_agreement.py) · [Report builder](../../../scripts/r48_reports.py)
