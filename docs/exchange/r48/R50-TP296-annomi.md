# R50-TP296-annomi · Do joint cues predict the next client’s expressed direction?

**1. Question and registration.** Do joint cues predict the next client’s expressed direction? Compare held-out log loss with surface, return and matched-rank lexical forecasts.

**2. Sample and exclusions.** AnnoMI, five session-disjoint folds. Use only the preceding client and therapist turns. Of 4,651 triples from 133 sessions, exclude 2,882 with neutral or tied votes. Of 1,769 retained in 122 sessions, 1,216 favored change talk.

**3. Calibration.** 199/200 planted gains, zero calls in either synthetic null. Synthetic binary predictions and saved empirical losses verified. Use 2,000 resamples of whole sessions.

**4. Result.** **Unresolved.** The point estimates favored the joint model. All three 95% intervals included zero. Positive gain means lower joint log loss. Row-level AUCs for surface, approval, lexical and joint respectively were 0.505066, 0.529809, 0.541527, 0.568224.

| Sample | Rival | Rows | Groups | Rival loss | Joint loss | Gain | 95% interval | One-sided p |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| annomi | Surface | 1769 | 122 | 0.654657 | 0.642586 | 0.012071 | -0.000038 to 0.024540 | 0.027986 |
| annomi | Approval | 1769 | 122 | 0.650661 | 0.642586 | 0.008075 | -0.002993 to 0.019003 | 0.082959 |
| annomi | Lexical | 1769 | 122 | 0.644568 | 0.642586 | 0.001982 | -0.008547 to 0.012017 | 0.362319 |

**5. Competing explanations.** The return model transfers from Cheng. Reply style, topic and sample selection may explain apparent differences. The AUCs weight individual rows and the loss gives equal weight to clusters.

**6. Engine decision.** Retain the measured component in C1. No standalone admission.

**7. Scope.** Expressed direction in a client turn cannot establish subsequent behavior or a treatment effect.

[TP296-annomi.json](../../../docs/exchange/r50/jan01a/results/TP296-annomi.json) · [REGISTRATION.md](../../../docs/exchange/r50/jan01a/REGISTRATION.md) · [C1_SPARK.md](../../../docs/exchange/r50/jan01a/C1_SPARK.md) · [STAGE0_QUALIFICATION.md](../../../docs/exchange/r50/jan01a/STAGE0_QUALIFICATION.md) · [Report builder](../../../scripts/r48_reports.py)
