# R50-TP296-ext-scenario · Can one omitted scenario explain the direction of the repair result?

**1. Question and registration.** Can one omitted scenario explain the direction of the repair result? Use each held-out loss once. Omit a contribution without refitting.

**2. Sample and exclusions.** Same two Cheng cohorts as TP296-cheng, in the original sorted scenario order. Eight held-out folds and 1,604 participant rows. Each within-study omission retains three strata.

**3. Calibration.** Reconcile all eight contributions with the original forecasts. Enumerate the 16 sign flips of the four residual sums in each study. The smallest possible one-sided p is .0625.

**4. Result.** **Direction preserved versus approval.** Relative to approval, Study 2 lost in four of four scenarios. Study 3 gained in three of four. No omission reversed either study’s pooled direction against approval. Exact one-sided sign probabilities for surface, approval and lexical were 1, 1 and .9375 in Study 2 and .1875, .125 and .5625 in Study 3.

| Study | Scenario | Rows | Surface | Approval | Lexical | Omit vs surface | Omit vs approval | Omit vs lexical |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| S2 | 1 | 205 | -0.168416 | -0.170662 | -0.180092 | -0.846234 | -0.841714 | -0.401018 |
| S2 | 2 | 197 | -0.777113 | -0.732378 | -0.600393 | -0.639749 | -0.650567 | -0.261699 |
| S2 | 3 | 206 | -1.178418 | -1.187672 | -0.618721 | -0.499440 | -0.492495 | -0.250287 |
| S2 | 4 | 196 | -0.566574 | -0.587999 | 0.028185 | -0.707847 | -0.697244 | -0.464889 |
| S3 | 1 | 205 | 0.017137 | 0.010015 | -0.017680 | 0.006799 | 0.007700 | 0.005920 |
| S3 | 2 | 198 | -0.015999 | -0.005917 | 0.007041 | 0.017818 | 0.012966 | -0.002485 |
| S3 | 3 | 199 | 0.020631 | 0.017402 | 0.010252 | 0.005745 | 0.005276 | -0.003564 |
| S3 | 4 | 198 | 0.015696 | 0.011564 | 0.000446 | 0.007393 | 0.007217 | -0.000316 |

**5. Competing explanations.** Reliance on four scenarios limits generalization. Positive cells favor joint predictions.

**6. Engine decision.** Retain all scenarios and the original primary weights.

**7. Scope.** These sensitivity summaries add no independent test to the Holm family.

[TP296-ext-scenario.json](../../../docs/exchange/r50/jan01a/results/TP296-ext-scenario.json) · [REGISTRATION.md](../../../docs/exchange/r50/jan01a/REGISTRATION.md) · [C1_SPARK.md](../../../docs/exchange/r50/jan01a/C1_SPARK.md) · [STAGE0_QUALIFICATION.md](../../../docs/exchange/r50/jan01a/STAGE0_QUALIFICATION.md) · [Report builder](../../../scripts/r48_reports.py)
