# R42-TP216-transfer · Can a supplied cue mapping survive role reversal?

**1. Question and prediction.** Can a supplied cue mapping survive role reversal? A known alignment should help an additive model under reversal.

**2. Source and size.** Class P. Generated fixtures only, weekend B registration. 300 unseen generated people with four unseen tasks each, 300 absent observations. Elapsed 0.065 seconds.

**3. Registered quantities.**

| model | availability | held trials | development nats | test nats |
| --- | --- | --- | --- | --- |
| direct | all | 1200 | 0.6485667 | 0.7313886 |
| direct | absent | 300 | 0.6485667 | 0.6857166 |
| direct | observed | 900 | 0.6485667 | 0.7466126 |
| scrambled | all | 1200 | 0.6495056 | 0.7317673 |
| scrambled | absent | 300 | 0.6495056 | 0.6857463 |
| scrambled | observed | 900 | 0.6495056 | 0.7471076 |
| aligned | all | 1200 | 0.5469321 | 0.5507852 |
| aligned | absent | 300 | 0.5469321 | 0.6917094 |
| aligned | observed | 900 | 0.5469321 | 0.5038105 |

**4. Verdict.** **Constructed check.** Aligned cues saved .180603 nats [ .150607, .209720 ] against direct additive inputs. Zero of 200 matched shuffles passed.

**5. Limit.** The mapping was supplied. This does not show that it was learned. See TP216-interaction for an ordinary crossed rival. No ledger row. Earlier measurements retain their original status.

**6. Withholding and release.** Individual records, texts, identities and fitted personal weights stay with the source. All available group statistics are reportable under DC.

**7. Tables and code.** [TP216-transfer.json](../../../docs/exchange/r42/dec18b/block-150/results/TP216-transfer.json) · [TOMPATHY_0.3_ENGINE_WEEK_PACKET_2026-12-18_B.md](../../../TOMPATHY_0.3_ENGINE_WEEK_PACKET_2026-12-18_B.md) · [w39_dec18b_roles.py](../../../scripts/w39_dec18b_roles.py) · [spark_cpu-plan.json](../../../docs/exchange/r42/dec18b/block-150/spark_cpu-plan.json) · [SECOND_BLOCK.md](../../../docs/exchange/r42/dec18b/SECOND_BLOCK.md) · [Report builder](../../../scripts/r48_reports.py)
