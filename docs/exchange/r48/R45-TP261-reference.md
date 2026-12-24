# R45-TP261-reference · Why did the known-state control fail to qualify?

**1. Question and registration.** Why did the known-state control fail to qualify? Weakness may persist before the confidence threshold.

**2. Sample and exclusions.** The 1,200 saved TP261 panels. Verified full digest with no new fits. Nine banks of 100 planted worlds, each with 16 held streams. Three more null banks checked by hash.

**3. Calibration.** Original detection used 2,000 draws. Here the sign audit compares saved values directly to both rival scores, verifying the means to 1e-12.

**4. Result.** **Description.** Even before interval screening, the current-state term never improved either score on the rank-eight or rank-twelve panels.

| World | Positive vs drift | vs coupled | Mean gain vs drift | vs coupled | Median selected rank |
| --- | --- | --- | --- | --- | --- |
| plant-12-0.5 | 0 | 0 | -0.210951 | -0.153932 | 3 |
| plant-12-1.0 | 0 | 0 | -0.275728 | -0.232077 | 3 |
| plant-12-2.0 | 0 | 0 | -0.520727 | -0.461637 | 3 |
| plant-4-0.5 | 1 | 2 | -0.116966 | -0.062275 | 3 |
| plant-4-1.0 | 2 | 6 | -0.131850 | -0.081523 | 3 |
| plant-4-2.0 | 2 | 5 | -0.215512 | -0.153936 | 3 |
| plant-8-0.5 | 0 | 0 | -0.180889 | -0.133524 | 3 |
| plant-8-1.0 | 0 | 0 | -0.238904 | -0.203756 | 3 |
| plant-8-2.0 | 0 | 0 | -0.469486 | -0.420767 | 3 |

**5. Competing explanations.** Adding an uncentered current state to a linear model of prefix-centered observations does not give an optimal forecast distribution. Held log scores also depend on residual scatter. The saved aggregates do not isolate these mechanisms.

**6. Engine decision.** Keep the failure. Any later oracle study needs its own prospectively tested forecast distribution.

**7. Scope.** The lowest tested rank was three, so the frequent rank-four matches within two do not demonstrate rank recovery.

[TP261-reference.json](../../../docs/exchange/r45/dec23a/results/TP261-reference.json) · [REGISTRATION.md](../../../docs/exchange/r45/dec23a/REGISTRATION.md) · [GPT_PREFLIGHT_REVIEW.md](../../../docs/exchange/r45/dec23a/GPT_PREFLIGHT_REVIEW.md) · [Report builder](../../../scripts/r48_reports.py)
