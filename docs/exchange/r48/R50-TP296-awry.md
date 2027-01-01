# R50-TP296-awry · Do joint cues improve early warnings of an attack or removal?

**1. Question and registration.** Do joint cues improve early warnings of an attack or removal? The joint model should lower log loss relative to surface cues and predicted approval.

**2. Sample and exclusions.** Conversations Gone Awry, Wikipedia Talk and ChangeMyView. Use the opening and first reply only. Labels describe a later attack or final-comment removal. 1,714 Wikipedia pairs on 1,517 pages. 2,568 ChangeMyView pairs with 5,136 released conversation keys.

**3. Calibration.** Five grouped folds, four models on identical rows. Average conversation losses within connected groups. Resample groups 2,000 times. Favorable gains are positive.

**4. Result.** **Description.** No interval excluded zero. Against approval the gains were +.002636 on Wikipedia and −.000257 on ChangeMyView.

| Panel | Model | Log loss | Joint gain [95%] | Pair concordance |
| --- | --- | --- | --- | --- |
| Wikipedia | surface | 0.693361 | +0.002593 [-0.001187, +0.006008] | 0.5079 |
| Wikipedia | approval | 0.693403 | +0.002636 [-0.001071, +0.006084] | 0.5076 |
| Wikipedia | lexical | 0.692452 | +0.001684 [-0.002187, +0.005525] | 0.5438 |
| Wikipedia | joint | 0.690768 | reference | 0.5490 |
| ChangeMyView | surface | 0.693027 | -0.000272 [-0.002416, +0.001736] | 0.5029 |
| ChangeMyView | approval | 0.693043 | -0.000257 [-0.002281, +0.001713] | 0.5101 |
| ChangeMyView | lexical | 0.691137 | -0.002162 [-0.004311, +0.000016] | 0.5514 |
| ChangeMyView | joint | 0.693300 | reference | 0.5315 |

**5. Competing explanations.** Joint predictions ranked the positive conversation higher in 54.9% of Wikipedia pairs and 53.2% on ChangeMyView. The lexical control reached 55.1% on the latter.

**6. Engine decision.** Retain both estimates under one Awry weight. The five-position adjustment waits for the other comparisons.

**7. Scope.** The CMV projection identifies conversations. It cannot establish independence across unseen parent posts. Matched pairs cannot estimate population prevalence. A removal is a moderator action.

[TP296-awry.json](../../../docs/exchange/r50/jan01a/results/TP296-awry.json) · [REGISTRATION.md](../../../docs/exchange/r50/jan01a/REGISTRATION.md) · [STAGE0_QUALIFICATION.md](../../../docs/exchange/r50/jan01a/STAGE0_QUALIFICATION.md) · [C1_SPARK.md](../../../docs/exchange/r50/jan01a/C1_SPARK.md) · [C1_APPROVAL.md](../../../docs/exchange/r50/jan01a/C1_APPROVAL.md) · [C1_FORUM.md](../../../docs/exchange/r50/jan01a/C1_FORUM.md) · [REPAIR_FORUM.md](../../../docs/exchange/r50/jan01a/REPAIR_FORUM.md) · [Report builder](../../../scripts/r48_reports.py)
