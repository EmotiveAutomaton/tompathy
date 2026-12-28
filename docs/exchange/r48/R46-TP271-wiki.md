# R46-TP271-wiki · Do five room directions and their interactions improve prediction beyond solo text scores?

**1. Question and registration.** Do five room directions and their interactions improve prediction beyond solo text scores? The room terms should reduce loss relative to solo scores. The controls assess whether information outside them can reverse the direction of a fitted change.

**2. Sample and exclusions.** Cornell ConvoKit Wikipedia Conversations Gone Awry. Matched opening exchanges and the speaker-isolated subset. Wikipedia isolated 445 rows in 445 groups. Wikipedia all 1,714 rows in 1,714 groups. Each of five outer folds held out complete groups.

**3. Calibration.** Loss is binary cross-entropy, including fractional outcomes for disagreement. Positive contrasts favor the room interaction model. Intervals use 2,000 paired draws of held groups with forecasts fixed. Calibration uses ten equal-count bins.

**4. Result.** **Description.** Reference-direction gains over solo scores in nats were Wikipedia all +0.00524 [+0.00115, +0.00921].

| Panel | Model | Loss in nats | Loss minus room with interactions [95% interval] | Calibration error | Hybrid sign agreement |
| --- | --- | --- | --- | --- | --- |
| Wikipedia isolated | Plain | 0.68761 | +0.01839 [-0.00259, +0.03980] | 0.08582 | — |
| Wikipedia isolated | Solo | 0.67412 | +0.00490 [-0.00573, +0.01540] | 0.05307 | — |
| Wikipedia isolated | Solo plus room | 0.66757 | -0.00165 [-0.00621, +0.00275] | 0.05978 | — |
| Wikipedia isolated | Room with interactions | 0.66922 | +0.00000 [+0.00000, +0.00000] | 0.06006 | — |
| Wikipedia isolated | Rank 43 | 0.69215 | +0.02293 [+0.00061, +0.04440] | 0.09947 | — |
| Wikipedia isolated | Full | 0.67470 | +0.00547 [-0.01442, +0.02527] | 0.07837 | — |
| Wikipedia isolated | Hybrid | 0.67016 | +0.00093 [-0.00089, +0.00292] | 0.04497 | 95.73% / 100.00% / 99.10% / 100.00% |
| Wikipedia all | Plain | 0.69362 | +0.01291 [+0.00471, +0.02135] | 0.06394 | — |
| Wikipedia all | Solo | 0.68595 | +0.00524 [+0.00115, +0.00921] | 0.06782 | — |
| Wikipedia all | Solo plus room | 0.68157 | +0.00085 [-0.00062, +0.00229] | 0.05663 | — |
| Wikipedia all | Room with interactions | 0.68071 | +0.00000 [+0.00000, +0.00000] | 0.05885 | — |
| Wikipedia all | Rank 43 | 0.67457 | -0.00615 [-0.01389, +0.00129] | 0.05582 | — |
| Wikipedia all | Full | 0.67048 | -0.01024 [-0.01735, -0.00292] | 0.05525 | — |
| Wikipedia all | Hybrid | 0.68205 | +0.00134 [-0.00404, +0.00712] | 0.06326 | 98.95% / 94.57% / 91.13% / 99.42% |

**5. Competing explanations.** Plain language features, calibrated solo scores, main effects, a rank-43 representation and a full embedding test competing explanations. The hybrid adds a training-orthogonal residual.

**6. Engine decision.** Keep these reference estimates separate from the independently anchored room test. There is no primary decision from this panel.

**7. Scope.** A reference direction can encode subject or length. The four percentages compare fixed and recomputed residuals after raising RAGE, CARE, PLAY and conflict in that order. Neither a zero effect nor a sign reversal counts as agreement. The analysis conditions on observed raters. It does not identify a causal intervention.

[TP271-wiki.json](../../../docs/exchange/r46/dec26a/results/TP271-wiki.json) · [REGISTRATION.md](../../../docs/exchange/r46/dec26a/REGISTRATION.md) · [GPT_PREFLIGHT_REVIEW.md](../../../docs/exchange/r46/dec26a/GPT_PREFLIGHT_REVIEW.md) · [Report builder](../../../scripts/r48_reports.py)
