# R42-TP199-rage · Among answered messages, which incoming readings were associated with a high-RAGE reply?

**1. Question and prediction.** Among answered messages, which incoming readings were associated with a high-RAGE reply? Use the prior high-RAGE outcome and the same ten simple models, each holding message length and administrator status.

**2. Source and size.** Class P. Wikipedia Talk, ConvoKit, CC BY-SA 4.0. The TP79 edges were capped at 30 per addressee by a seed 0 shuffle. The ten readings use the saved encoder and heads. 21,244 answered messages to 6,740 addressees. The intervals use 1,175 with variation in this reply outcome.

**3. Registered quantities.**

| Incoming reading | Log odds slope | 95% lower | 95% upper | Informative recipients |
| --- | --- | --- | --- | --- |
| CARE | -0.955526 | -2.641573 | 0.730522 | 1175 |
| DISGUST | 1.918616 | 0.838934 | 2.998299 | 1175 |
| FEAR | -0.69171 | -3.943455 | 2.560034 | 1175 |
| LUST | -6.819657 | -13.62361 | -0.015699 | 1175 |
| PLAY | -0.073484 | -1.493619 | 1.346651 | 1175 |
| PRIDE | -1.217694 | -3.437344 | 1.001956 | 1175 |
| RAGE | 3.589635 | 2.942074 | 4.237196 | 1175 |
| SADNESS | 0.874381 | -0.358057 | 2.106819 | 1175 |
| SEEKING | -2.708519 | -3.818059 | -1.598979 | 1175 |
| SHAME | 9.470045 | 4.876673 | 14.06342 | 1175 |

**4. Verdict.** **description.** The estimates condition on receiving a reply. They do not enter the crossing decision.

**5. Limit.** The scores describe the sender’s words. We cannot observe how the recipient felt. A question or the type of exchange could affect the reply. A single factor with opposite loadings or two general states can also produce a crossing. The five names were screened against unpleasantness before either half was opened. A high score comes from the saved model and threshold. It cannot establish actual anger. TP79 asked about rank. This comparison uses types of incoming message. No literature search or novelty claim.

**6. Withholding and release.** Individual records, texts, identities and fitted personal weights stay with the source. All available group statistics are reportable under DC.

**7. Tables and code.** [TP199-rage.json](../../../docs/exchange/r42/block-113/results/TP199-rage.json) · [TOMPATHY_0.3_ENGINE_PACKET_2026-12-16.md](../../../TOMPATHY_0.3_ENGINE_PACKET_2026-12-16.md) · [w39_week42_answer_count.py](../../../scripts/w39_week42_answer_count.py) · [w39_week42_crossing.py](../../../scripts/w39_week42_crossing.py) · [w39_week42_cpu16.py](../../../scripts/w39_week42_cpu16.py) · [Report builder](../../../scripts/r48_reports.py)
