# R45-TP261-cal · Can the unwhitened forecasts identify imposed plateaus?

**1. Question and registration.** Can the unwhitened forecasts identify imposed plateaus? At least one coupled estimator should recover known states.

**2. Sample and exclusions.** 1,200 paired synthetic worlds with matched training-fitted Student t scoring for all forecasts. 40 dyads of 64 steps per panel. Training 16, validation eight, test 16. Horizons one, three and six.

**3. Calibration.** Entries are counts per 100. Hits require .005 nats and a positive lower bound in 2,000 paired draws. Rank means within two. Need 80 strongest hits with 16 of first 20, monotonic recovery, 80 rank hits, zero median error and at most ten calls per null or 24 pooled. A held-future perturbation and a reference density check passed.

**4. Result.** **Could not say.** No estimator qualified. Even the predictor given the current simulated state had zero strongest-dose calls for all three ranks.

| Method | Hits K4 | K8 | K12 | Rank K4 | K8 | K12 | Drift | Shot | Echo |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| solo_hopfield | 0 | 0 | 0 | 99 | 2 | 0 | 0 | 0 | 0 |
| solo_sticky | 0 | 0 | 0 | 100 | 3 | 0 | 0 | 0 | 0 |
| solo_ged | 0 | 0 | 0 | 100 | 1 | 0 | 0 | 0 | 0 |
| solo_polytope | 1 | 0 | 0 | 97 | 11 | 0 | 1 | 0 | 0 |
| solo_hawkes | 0 | 0 | 0 | 100 | 2 | 0 | 0 | 0 | 0 |
| solo_seqnmf | 0 | 0 | 0 | 96 | 8 | 0 | 0 | 0 | 0 |
| dyad_hopfield | 0 | 0 | 0 | 100 | 3 | 0 | 0 | 0 | 0 |
| dyad_sticky | 0 | 0 | 0 | 100 | 4 | 0 | 0 | 0 | 0 |
| dyad_ged | 0 | 0 | 0 | 100 | 0 | 0 | 0 | 0 | 0 |
| dyad_polytope | 0 | 0 | 0 | 96 | 9 | 1 | 0 | 0 | 0 |
| dyad_hawkes | 0 | 0 | 0 | 100 | 2 | 0 | 0 | 0 | 0 |
| dyad_seqnmf | 0 | 0 | 0 | 96 | 9 | 1 | 0 | 0 | 1 |
| oracle | 0 | 0 | 0 | given | given | given | 0 | 0 | 0 |

**5. Competing explanations.** The reference adds the current state to a fitted linear forecaster. It has no access to future transitions. Its mean strongest-dose differences from the coupled rival were −.154, −.421 and −.462 nats. This is a failed positive control.

**6. Engine decision.** Leave human trajectories closed. B06 stopped at a fixture argument before simulation. B07 corrected that call and saved 1,200 panels.

**7. Scope.** These are operational approximations. They cannot establish that conversations lack discrete states.

[TP261-cal.json](../../../docs/exchange/r45/dec23a/results/TP261-cal.json) · [REGISTRATION.md](../../../docs/exchange/r45/dec23a/REGISTRATION.md) · [GPT_PREFLIGHT_REVIEW.md](../../../docs/exchange/r45/dec23a/GPT_PREFLIGHT_REVIEW.md) · [Report builder](../../../scripts/r48_reports.py)
