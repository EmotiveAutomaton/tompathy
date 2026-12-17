# R42-TP199-count · Are there enough addressees who sometimes answered, and which readings track unpleasantness?

**1. Question and prediction.** Are there enough addressees who sometimes answered, and which readings track unpleasantness? Require 2,000 addressees with differing replies. Retain only varying unpleasant channels with a positive rank correlation.

**2. Source and size.** Class P. Wikipedia Talk, ConvoKit, CC BY-SA 4.0. The TP79 edges were capped at 30 per addressee by a seed 0 shuffle. The ten readings use the saved encoder and heads. 90,905 original edges, 75,258 after the cap, 18,460 addressees. The rank check covers 38,329 incoming messages with a matched score.

**3. Registered quantities.**

| Reading | Spearman correlation | Retained |
| --- | --- | --- |
| SADNESS | 0.150573 | yes |
| RAGE | 0.392338 | yes |
| FEAR | 0.136255 | yes |
| DISGUST | 0.314777 | yes |
| SHAME | 0.265734 | yes |

**4. Verdict.** **binding.** 5,532 addressees answered some messages and left others unanswered across 53,888 edges. No column was constant. All five qualified. Q61 uses the Q33 base. Rebuilding the ten readings from the saved base and heads reproduced every saved score exactly.

**5. Limit.** The scores describe the sender’s words. We cannot observe how the recipient felt. A question or the type of exchange could affect the reply. A single factor with opposite loadings or two general states can also produce a crossing. The five names were screened against unpleasantness before either half was opened. TP79 asked about rank. This comparison uses types of incoming message. No literature search or novelty claim.

**6. Withholding and release.** Individual records, texts, identities and fitted personal weights stay with the source. All available group statistics are reportable under DC.

**7. Tables and code.** [TP199-count.json](../../../docs/exchange/r42/block-113/results/TP199-count.json) · [TOMPATHY_0.3_ENGINE_PACKET_2026-12-16.md](../../../TOMPATHY_0.3_ENGINE_PACKET_2026-12-16.md) · [w39_week42_answer_count.py](../../../scripts/w39_week42_answer_count.py) · [w39_week42_crossing.py](../../../scripts/w39_week42_crossing.py) · [w39_week42_cpu16.py](../../../scripts/w39_week42_cpu16.py) · [Report builder](../../../scripts/r48_reports.py)
