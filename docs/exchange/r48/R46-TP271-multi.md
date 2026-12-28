# R46-TP271-multi · Do five room directions and their interactions improve prediction beyond solo text scores?

**1. Question and registration.** Do five room directions and their interactions improve prediction beyond solo text scores? The room terms should reduce loss relative to solo scores. The controls assess whether information outside them can reverse the direction of a fitted change.

**2. Sample and exclusions.** MultiPref. The outcome is the chance that two distinct raters disagree on a menu. MultiPref disagreement 10,461 rows in 5,323 groups. Each of five outer folds held out complete groups.

**3. Calibration.** Loss is binary cross-entropy, including fractional outcomes for disagreement. Positive contrasts favor the room interaction model. Intervals use 2,000 paired draws of held groups with forecasts fixed. Calibration uses ten equal-count bins.

**4. Result.** **Description.** Reference-direction gains over solo scores in nats were MultiPref disagreement -0.00020 [-0.00035, -0.00006].

| Panel | Model | Loss in nats | Loss minus room with interactions [95% interval] | Calibration error | Hybrid sign agreement |
| --- | --- | --- | --- | --- | --- |
| MultiPref disagreement | Plain | 0.63840 | -0.00040 [-0.00093, +0.00014] | 0.00988 | — |
| MultiPref disagreement | Solo | 0.63860 | -0.00020 [-0.00035, -0.00006] | 0.00803 | — |
| MultiPref disagreement | Solo plus room | 0.63864 | -0.00016 [-0.00030, -0.00002] | 0.00805 | — |
| MultiPref disagreement | Room with interactions | 0.63880 | +0.00000 [+0.00000, +0.00000] | 0.01026 | — |
| MultiPref disagreement | Rank 43 | 0.63929 | +0.00049 [-0.00020, +0.00125] | 0.00652 | — |
| MultiPref disagreement | Full | 0.63911 | +0.00031 [-0.00035, +0.00103] | 0.00850 | — |
| MultiPref disagreement | Hybrid | 0.63850 | -0.00030 [-0.00065, +0.00007] | 0.00937 | 96.86% / 84.31% / 93.37% / 72.57% |

**5. Competing explanations.** Plain language features, calibrated solo scores, main effects, a rank-43 representation and a full embedding test competing explanations. The hybrid adds a training-orthogonal residual.

**6. Engine decision.** Keep these reference estimates separate from the independently anchored room test. There is no primary decision from this panel.

**7. Scope.** A reference direction can encode subject or length. The four percentages compare fixed and recomputed residuals after raising RAGE, CARE, PLAY and conflict in that order. Neither a zero effect nor a sign reversal counts as agreement. The analysis conditions on observed raters. It does not identify a causal intervention.

[TP271-multi.json](../../../docs/exchange/r46/dec26a/results/TP271-multi.json) · [REGISTRATION.md](../../../docs/exchange/r46/dec26a/REGISTRATION.md) · [GPT_PREFLIGHT_REVIEW.md](../../../docs/exchange/r46/dec26a/GPT_PREFLIGHT_REVIEW.md) · [Report builder](../../../scripts/r48_reports.py)
