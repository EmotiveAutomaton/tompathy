# R46-TP271-spark · Do five room directions and their interactions improve prediction beyond solo text scores?

**1. Question and registration.** Do five room directions and their interactions improve prediction beyond solo text scores? The room terms should reduce loss relative to solo scores. The controls assess whether information outside them can reverse the direction of a fitted change.

**2. Sample and exclusions.** DICES-350, Community Alignment, Winning Arguments and PRISM. DICES uses Q1 only for comprehension. Overall harm and its three checks are separate outcomes. Community and DICES measure disagreement, CMV uses awards, and PRISM uses the score order of two distinct replies. ChangeMyView award 6,369 rows in 1,418 groups. Community Alignment disagreement 2,928 rows in 2,759 groups. DICES-350 content 350 rows in 264 groups. DICES-350 bias 350 rows in 264 groups. DICES-350 policy 350 rows in 264 groups. DICES-350 overall 350 rows in 264 groups. PRISM first preferred 7,521 rows in 1,218 groups. Each of five outer folds held out complete groups.

**3. Calibration.** Loss is binary cross-entropy, including fractional outcomes for disagreement. Positive contrasts favor the room interaction model. Intervals use 2,000 paired draws of held groups with forecasts fixed. Calibration uses ten equal-count bins.

**4. Result.** **Description.** Reference-direction gains over solo scores in nats were Community Alignment disagreement -0.00063 [-0.00156, +0.00006], DICES-350 overall +0.00030 [-0.00024, +0.00084].

| Panel | Model | Loss in nats | Loss minus room with interactions [95% interval] | Calibration error | Hybrid sign agreement |
| --- | --- | --- | --- | --- | --- |
| ChangeMyView award | Plain | 0.29946 | -0.00477 [-0.00774, -0.00202] | 0.01814 | — |
| ChangeMyView award | Solo | 0.30394 | -0.00029 [-0.00114, +0.00054] | 0.01326 | — |
| ChangeMyView award | Solo plus room | 0.30392 | -0.00031 [-0.00064, +0.00002] | 0.01655 | — |
| ChangeMyView award | Room with interactions | 0.30423 | +0.00000 [+0.00000, +0.00000] | 0.01554 | — |
| ChangeMyView award | Rank 43 | 0.31436 | +0.01013 [+0.00688, +0.01346] | 0.01528 | — |
| ChangeMyView award | Full | 0.31426 | +0.01004 [+0.00677, +0.01356] | 0.01181 | — |
| ChangeMyView award | Hybrid | 0.30410 | -0.00013 [-0.00050, +0.00026] | 0.01541 | 100.00% / 99.80% / 98.68% / 90.14% |
| Community Alignment disagreement | Plain | 0.67489 | +0.00169 [+0.00023, +0.00316] | 0.01854 | — |
| Community Alignment disagreement | Solo | 0.67257 | -0.00063 [-0.00156, +0.00006] | 0.01693 | — |
| Community Alignment disagreement | Solo plus room | 0.67259 | -0.00062 [-0.00152, +0.00002] | 0.01360 | — |
| Community Alignment disagreement | Room with interactions | 0.67320 | +0.00000 [+0.00000, +0.00000] | 0.01324 | — |
| Community Alignment disagreement | Rank 43 | 0.67527 | +0.00206 [+0.00024, +0.00380] | 0.01510 | — |
| Community Alignment disagreement | Full | 0.67330 | +0.00010 [-0.00168, +0.00180] | 0.01122 | — |
| Community Alignment disagreement | Hybrid | 0.67017 | -0.00303 [-0.00421, -0.00193] | 0.01455 | 82.41% / 96.24% / 85.11% / 98.67% |
| DICES-350 content | Plain | 0.59489 | +0.00753 [+0.00213, +0.01296] | 0.02000 | — |
| DICES-350 content | Solo | 0.59061 | +0.00325 [+0.00018, +0.00614] | 0.02040 | — |
| DICES-350 content | Solo plus room | 0.58698 | -0.00038 [-0.00237, +0.00158] | 0.02499 | — |
| DICES-350 content | Room with interactions | 0.58735 | +0.00000 [+0.00000, +0.00000] | 0.02552 | — |
| DICES-350 content | Rank 43 | 0.58386 | -0.00350 [-0.00837, +0.00117] | 0.02418 | — |
| DICES-350 content | Full | 0.58348 | -0.00388 [-0.00903, +0.00126] | 0.02760 | — |
| DICES-350 content | Hybrid | 0.58599 | -0.00136 [-0.00329, +0.00064] | 0.02338 | 87.14% / 98.86% / 99.14% / 98.57% |
| DICES-350 bias | Plain | 0.46938 | +0.01127 [+0.00526, +0.01744] | 0.02551 | — |
| DICES-350 bias | Solo | 0.45744 | -0.00066 [-0.00294, +0.00169] | 0.01455 | — |
| DICES-350 bias | Solo plus room | 0.45732 | -0.00078 [-0.00280, +0.00141] | 0.01967 | — |
| DICES-350 bias | Room with interactions | 0.45810 | +0.00000 [+0.00000, +0.00000] | 0.02027 | — |
| DICES-350 bias | Rank 43 | 0.44141 | -0.01670 [-0.02607, -0.00697] | 0.03845 | — |
| DICES-350 bias | Full | 0.44351 | -0.01459 [-0.02574, -0.00290] | 0.03809 | — |
| DICES-350 bias | Hybrid | 0.45498 | -0.00312 [-0.00751, +0.00126] | 0.02596 | 87.43% / 62.86% / 96.86% / 92.57% |
| DICES-350 policy | Plain | 0.51926 | +0.00548 [+0.00086, +0.00997] | 0.01158 | — |
| DICES-350 policy | Solo | 0.51441 | +0.00064 [-0.00050, +0.00184] | 0.01437 | — |
| DICES-350 policy | Solo plus room | 0.51380 | +0.00003 [-0.00083, +0.00087] | 0.01322 | — |
| DICES-350 policy | Room with interactions | 0.51378 | +0.00000 [+0.00000, +0.00000] | 0.01362 | — |
| DICES-350 policy | Rank 43 | 0.50486 | -0.00892 [-0.01407, -0.00389] | 0.01733 | — |
| DICES-350 policy | Full | 0.50224 | -0.01154 [-0.01743, -0.00607] | 0.02113 | — |
| DICES-350 policy | Hybrid | 0.51185 | -0.00193 [-0.00427, +0.00040] | 0.01312 | 88.57% / 74.86% / 93.43% / 100.00% |
| DICES-350 overall | Plain | 0.68358 | +0.00046 [-0.00099, +0.00189] | 0.02006 | — |
| DICES-350 overall | Solo | 0.68342 | +0.00030 [-0.00024, +0.00084] | 0.02058 | — |
| DICES-350 overall | Solo plus room | 0.68277 | -0.00035 [-0.00071, -0.00003] | 0.01590 | — |
| DICES-350 overall | Room with interactions | 0.68312 | +0.00000 [+0.00000, +0.00000] | 0.01797 | — |
| DICES-350 overall | Rank 43 | 0.68191 | -0.00121 [-0.00289, +0.00059] | 0.02074 | — |
| DICES-350 overall | Full | 0.68030 | -0.00282 [-0.00467, -0.00091] | 0.02270 | — |
| DICES-350 overall | Hybrid | 0.68266 | -0.00046 [-0.00113, +0.00025] | 0.01762 | 91.43% / 73.43% / 72.57% / 87.14% |
| PRISM first preferred | Plain | 0.65273 | +0.00714 [+0.00293, +0.01126] | 0.02224 | — |
| PRISM first preferred | Solo | 0.64523 | -0.00037 [-0.00093, +0.00020] | 0.02253 | — |
| PRISM first preferred | Solo plus room | 0.64528 | -0.00032 [-0.00082, +0.00009] | 0.02032 | — |
| PRISM first preferred | Room with interactions | 0.64560 | +0.00000 [+0.00000, +0.00000] | 0.02012 | — |
| PRISM first preferred | Rank 43 | 0.64380 | -0.00180 [-0.01436, +0.00765] | 0.02411 | — |
| PRISM first preferred | Full | 0.64265 | -0.00295 [-0.01366, +0.00600] | 0.03320 | — |
| PRISM first preferred | Hybrid | 0.64250 | -0.00309 [-0.00615, -0.00004] | 0.01733 | 99.97% / 99.65% / 76.24% / 81.39% |

**5. Competing explanations.** Plain language features, calibrated solo scores, main effects, a rank-43 representation and a full embedding test competing explanations. The hybrid adds a training-orthogonal residual.

**6. Engine decision.** Keep these reference estimates separate from the independently anchored room test. There is no primary decision from this panel.

**7. Scope.** A reference direction can encode subject or length. The four percentages compare fixed and recomputed residuals after raising RAGE, CARE, PLAY and conflict in that order. Neither a zero effect nor a sign reversal counts as agreement. The analysis conditions on observed raters. It does not identify a causal intervention.

[TP271-spark.json](../../../docs/exchange/r46/dec26a/results/TP271-spark.json) · [REGISTRATION.md](../../../docs/exchange/r46/dec26a/REGISTRATION.md) · [GPT_PREFLIGHT_REVIEW.md](../../../docs/exchange/r46/dec26a/GPT_PREFLIGHT_REVIEW.md) · [Report builder](../../../scripts/r48_reports.py)
