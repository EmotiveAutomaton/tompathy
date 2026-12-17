# R42-TP199-confirm · Did two unpleasant readings predict replies in opposite directions in the second half?

**1. Question and prediction.** Did two unpleasant readings predict replies in opposite directions in the second half? Fit each incoming reading separately within addressee, holding log word count and sender administrator status. Require both intervals to exclude zero with opposite signs, then require both signs to repeat.

**2. Source and size.** Class P. Wikipedia Talk, ConvoKit, CC BY-SA 4.0. The TP79 edges were capped at 30 per addressee by a seed 0 shuffle. The ten readings use the saved encoder and heads. 37,850 messages to 9,230 addressees in the second half. All ten fits converged. The table shows the five readings outside the pair search.

**3. Registered quantities.**

| Incoming reading | Log odds slope | 95% lower | 95% upper | Informative recipients |
| --- | --- | --- | --- | --- |
| CARE | -2.060451 | -2.765867 | -1.355035 | 2818 |
| LUST | -0.294143 | -1.744935 | 1.15665 | 2818 |
| PLAY | -0.149389 | -0.856837 | 0.55806 | 2818 |
| PRIDE | 0.654339 | -0.250281 | 1.558959 | 2818 |
| SEEKING | 0.994651 | 0.582662 | 1.40664 | 2818 |

**4. Verdict.** **could not say.** No pair qualified in the first half, so zero pairs could be confirmed. The calibration passed.

**5. Limit.** The scores describe the sender’s words. We cannot observe how the recipient felt. A question or the type of exchange could affect the reply. A single factor with opposite loadings or two general states can also produce a crossing. The five names were screened against unpleasantness before either half was opened. TP79 asked about rank. This comparison uses types of incoming message. No literature search or novelty claim.

**6. Withholding and release.** Individual records, texts, identities and fitted personal weights stay with the source. All available group statistics are reportable under DC.

**7. Tables and code.** [TP199-confirm.json](../../../docs/exchange/r42/block-113/results/TP199-confirm.json) · [TOMPATHY_0.3_ENGINE_PACKET_2026-12-16.md](../../../TOMPATHY_0.3_ENGINE_PACKET_2026-12-16.md) · [w39_week42_answer_count.py](../../../scripts/w39_week42_answer_count.py) · [w39_week42_crossing.py](../../../scripts/w39_week42_crossing.py) · [w39_week42_cpu16.py](../../../scripts/w39_week42_cpu16.py) · [Report builder](../../../scripts/r48_reports.py)
