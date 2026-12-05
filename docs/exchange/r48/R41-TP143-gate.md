# R41-TP143-gate · Do the two readers agree on the registered pilot distinctions?

**1. Question and prediction.** Do the two readers agree on the registered pilot distinctions? Test each registered field against the fixed .60 Cohen’s kappa threshold.

**2. Source and size.** Class P. Foundational Tests of the Need-Support Model, two disjoint pooled study families. 1,104 matched texts. All had valid answers from both readers.

**3. Registered quantities.**

| Field | Pairs | κ | Gate | Original order | B × W counts | Gate order | Gate counts |
| --- | --- | --- | --- | --- | --- | --- | --- |
| vs_bar | 1104 | 0.6690254 | passed | met, missed, neither | [[482, 0, 36], [48, 155, 19], [114, 5, 245]] | met, missed, neither | [[482, 0, 36], [48, 155, 19], [114, 5, 245]] |
| vs_others | 1104 | 0.5960876 | missed | better, worse, neither | [[22, 3, 10], [1, 28, 17], [23, 10, 990]] | better, worse, neither | [[22, 3, 10], [1, 28, 17], [23, 10, 990]] |
| vs_self | 1104 | 0.5848909 | missed | better, worse, neither | [[94, 0, 38], [3, 77, 61], [67, 10, 754]] | better, worse, neither | [[94, 0, 38], [3, 77, 61], [67, 10, 754]] |

**4. Verdict.** **one field passed.** Only the fixed standard cleared .60 (κ .66903). Prior self and other people gave .58489 and .59609.

**5. Limit.** Agreement measures consistency between these two readers. They can make the same mistake. Zell and Alicke (2010) documented local comparison effects in self-evaluation.

**6. Withholding and release.** Individual records, texts, identities and fitted personal weights stay with the source. All available group statistics are reportable under DC.

**7. Tables and code.** [TP143-gate.json](../../../docs/exchange/r41/block-14/results/TP143-gate.json) · [w39_week41_agreement.py](../../../scripts/w39_week41_agreement.py) · [Report builder](../../../scripts/r48_reports.py)
