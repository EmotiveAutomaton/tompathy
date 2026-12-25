# R45-TP261-matrix · Can 18 trajectory methods recover planted states across four forecast horizons?

**1. Question and registration.** Can 18 trajectory methods recover planted states across four forecast horizons? A model with genuine recovery should distinguish strong states from smooth drift, impulses and partner echoes.

**2. Sample and exclusions.** New synthetic panels only. Twelve original estimators and six constructed analogues. No human speech, rater data, negotiations or writing trajectories. 1,200 panels of 40 sequences, each split 16 for training, eight for selection and 16 for held scoring. Each design used 100 panels. The same innovations were paired across strengths. No human contributor cells.

**3. Calibration.** 2,000 paired draws over 16 held sequences per panel. Require .005 nats and a positive lower 95% bound, 80/100 detections at the highest dose and 16/20 early detections. At most one false call in any 100-panel null bank. Both density and prefix fixture errors were zero. All 1,200 ordered panels and decisions verified.

**4. Result.** **Calibration.** No method passed. Only the solo polytope detected one of 100 strong panels at each state count. Even the control supplied with the true current state detected zero of 100 at each count.

| Estimator | Detections /100 at K=4,8,12 | Within two /100 | Signed median rank errors | Nulls /100 drift, shot, echo |
| --- | --- | --- | --- | --- |
| solo_hopfield | 0, 0, 0 | 100, 2, 0 | -1.0, -5.0, -9.0 | 0, 0, 0 |
| solo_sticky | 0, 0, 0 | 100, 1, 0 | -1.0, -5.0, -9.0 | 0, 0, 0 |
| solo_ged | 0, 0, 0 | 100, 0, 0 | -1.0, -5.0, -9.0 | 0, 0, 0 |
| solo_polytope | 1, 1, 1 | 97, 7, 1 | -1.0, -5.0, -9.0 | 0, 0, 0 |
| solo_hawkes | 0, 0, 0 | 100, 4, 1 | -1.0, -5.0, -9.0 | 0, 1, 0 |
| solo_seqnmf | 0, 0, 0 | 96, 6, 1 | -1.0, -5.0, -9.0 | 0, 1, 0 |
| dyad_hopfield | 0, 0, 0 | 100, 4, 0 | -1.0, -5.0, -9.0 | 0, 0, 0 |
| dyad_sticky | 0, 0, 0 | 100, 2, 0 | -1.0, -5.0, -9.0 | 0, 0, 0 |
| dyad_ged | 0, 0, 0 | 100, 2, 0 | -1.0, -5.0, -9.0 | 0, 0, 0 |
| dyad_polytope | 0, 0, 0 | 95, 9, 0 | -1.0, -5.0, -9.0 | 0, 0, 0 |
| dyad_hawkes | 0, 0, 0 | 100, 2, 0 | -1.0, -5.0, -9.0 | 0, 0, 0 |
| dyad_seqnmf | 0, 0, 0 | 93, 8, 1 | -1.0, -5.0, -9.0 | 0, 0, 0 |
| tobit | 0, 0, 0 | 99, 4, 0 | -1.0, -5.0, -9.0 | 0, 0, 0 |
| wasserstein | 0, 0, 0 | 100, 6, 0 | -1.0, -5.0, -9.0 | 0, 0, 0 |
| duration | 0, 0, 0 | 98, 7, 2 | -1.0, -5.0, -9.0 | 0, 0, 0 |
| changepoint | 0, 0, 0 | 99, 7, 0 | -1.0, -5.0, -9.0 | 0, 0, 0 |
| slow | 0, 0, 0 | 100, 4, 0 | -1.0, -5.0, -9.0 | 0, 0, 0 |
| option | 0, 0, 0 | 100, 3, 0 | -1.0, -5.0, -9.0 | 0, 0, 0 |

**5. Competing explanations.** All arms use the same Student-t scoring rule and raw levels. The control still has to estimate a predictive mapping. Near-zero false calls accompanied near-zero detection.

**6. Engine decision.** Keep human fitting closed. Investigate the control and the forecast target on fresh simulations before drawing conclusions about the methods.

**7. Scope.** Failure of this measurement procedure cannot establish whether human emotions have discrete states.

[TP261-matrix.json](../../../docs/exchange/r45/dec23a/results/TP261-matrix.json) · [REGISTRATION.md](../../../docs/exchange/r45/dec23a/REGISTRATION.md) · [GPT_PREFLIGHT_REVIEW.md](../../../docs/exchange/r45/dec23a/GPT_PREFLIGHT_REVIEW.md) · [Report builder](../../../scripts/r48_reports.py)
