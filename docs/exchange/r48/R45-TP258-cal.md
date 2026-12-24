# R45-TP258-cal · Can a training-only residual recover signal when a topic shortcut reverses?

**1. Question and registration.** Can a training-only residual recover signal when a topic shortcut reverses? The reversed topic correlation should hurt full rank more.

**2. Sample and exclusions.** Synthetic Gaussian responses, 38 glass and 50 nuisance dimensions. 100 panels per world. Each has 2,000 training, 600 source validation and 1,000 target observations.

**3. Calibration.** At most 10 null calls, at least 80 joint shift wins, 16/20 planted and clamp bias below 1e-6. Largest observed clamp error was 3.11e-15.

**4. Result.** **Calibration.** Both null counts were zero. The middle plant was detected in 20 of the first 20 panels.

| Check | Calls / 100 |
| --- | --- |
| Full null | 0 |
| Hybrid null | 0 |
| Shift both beat full | 100 |
| .10 SD | 28 |
| .25 SD | 100 |
| .40 SD | 100 |

**5. Competing explanations.** The source validation environment lacks the shortcut. It can favor stronger residual shrinkage before target scoring. Maximum training cross-covariance was 3.24e-15 or less.

**6. Engine decision.** The synthetic projection passed. Verify the heads and target domains separately.

**7. Scope.** A clamp holds the residual fixed by design and gives no evidence of causal control over a person.

[TP258-cal.json](../../../docs/exchange/r45/dec23a/results/TP258-cal.json) · [REGISTRATION.md](../../../docs/exchange/r45/dec23a/REGISTRATION.md) · [GPT_PREFLIGHT_REVIEW.md](../../../docs/exchange/r45/dec23a/GPT_PREFLIGHT_REVIEW.md) · [Report builder](../../../scripts/r48_reports.py)
