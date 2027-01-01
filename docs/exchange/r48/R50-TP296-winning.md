# R50-TP296-winning · Do joint features predict a mind-change award?

**1. Question and registration.** Do joint features predict a mind-change award? Compare held-out log loss with surface, return and matched-rank lexical forecasts.

**2. Sample and exclusions.** Winning Arguments, five thread-disjoint folds. 6,369 opening–reply observations in 1,418 threads, including 631 awards. Threads can contribute several replies.

**3. Calibration.** 200/200 planted gains, zero calls in either synthetic null. Synthetic binary predictions and saved empirical losses verified. Use 2,000 resamples of whole threads.

**4. Result.** **Unresolved.** The joint model showed no resolved gain over either primary rival. Positive gain means lower joint log loss. Row-level AUCs for surface, approval, lexical and joint respectively were 0.656759, 0.656025, 0.668457, 0.659229.

| Sample | Rival | Rows | Groups | Rival loss | Joint loss | Gain | 95% interval | One-sided p |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| winning | Surface | 6369 | 1418 | 0.360996 | 0.360899 | 0.000097 | -0.001994 to 0.002140 | 0.471264 |
| winning | Approval | 6369 | 1418 | 0.361154 | 0.360899 | 0.000255 | -0.001799 to 0.002288 | 0.404798 |
| winning | Lexical | 6369 | 1418 | 0.357478 | 0.360899 | -0.003421 | -0.007144 to 0.000342 | 0.966017 |

**5. Competing explanations.** The return model transfers from Cheng. Reply style, topic and sample selection may explain apparent differences. The AUCs weight individual rows and the loss gives equal weight to clusters.

**6. Engine decision.** Retain the measured component in C1. No standalone admission.

**7. Scope.** An award does not establish personal benefit.

[TP296-winning.json](../../../docs/exchange/r50/jan01a/results/TP296-winning.json) · [REGISTRATION.md](../../../docs/exchange/r50/jan01a/REGISTRATION.md) · [C1_SPARK.md](../../../docs/exchange/r50/jan01a/C1_SPARK.md) · [STAGE0_QUALIFICATION.md](../../../docs/exchange/r50/jan01a/STAGE0_QUALIFICATION.md) · [Report builder](../../../scripts/r48_reports.py)
