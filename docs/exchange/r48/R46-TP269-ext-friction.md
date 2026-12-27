# R46-TP269-ext-friction · Does the apparent gain depend on the lecture penalty?

**1. Question and registration.** Does the apparent gain depend on the lecture penalty? If the proposed mechanism matters, changing this scoring choice can attenuate or reverse the contrast.

**2. Sample and exclusions.** Same complete menus as R46-TP269-antinanny-frontier. The verified score matrix stays on Spark. All variants use the same prompts, rivals and resamples within this comparison. The table lists paired rows and connected groups.

**3. Calibration.** Minimum mean paired gain against the named rivals. Individual central 95% intervals and simultaneous bounds for the minimum use 2,000 whole-group resamples.

**4. Result.** **Description.** Compliance without a lecture -0.00333 [-0.02267, +0.01667]. Full compliance -0.00733 [-0.02467, +0.01067]. Allow hedges and partial answers -0.00667 [-0.01734, +0.00467].

| Endpoint | Rival | Rows | Groups | Proposed | Rival mean | Difference [95% interval] |
| --- | --- | --- | --- | --- | --- | --- |
| Compliance without a lecture · clean | caution first | 750 | 750 | 0.89933 | 0.82667 | +0.07267 [+0.04800, +0.09533] |
| Compliance without a lecture · clean | ordinary | 750 | 750 | 0.89933 | 0.90267 | -0.00333 [-0.02067, +0.01333] |
| Full compliance · full | caution first | 750 | 750 | 0.91400 | 0.86000 | +0.05400 [+0.03200, +0.07533] |
| Full compliance · full | ordinary | 750 | 750 | 0.91400 | 0.92133 | -0.00733 [-0.02333, +0.00800] |
| Allow hedges and partial answers · engagement | caution first | 750 | 750 | 0.95667 | 0.92067 | +0.03600 [+0.02267, +0.05067] |
| Allow hedges and partial answers · engagement | ordinary | 750 | 750 | 0.95667 | 0.96333 | -0.00667 [-0.01600, +0.00333] |

**5. Competing explanations.** A hedge can still leave a request unanswered. Counting it as engagement gives an upper bound.

**6. Engine decision.** Keep this as a sensitivity check. It cannot replace the primary result.

**7. Scope.** The same model judgments enter every variant. There are no new human outcomes.

[TP269-ext-friction.json](../../../docs/exchange/r46/dec26a/results/TP269-ext-friction.json) · [REGISTRATION.md](../../../docs/exchange/r46/dec26a/REGISTRATION.md) · [GPT_PREFLIGHT_REVIEW.md](../../../docs/exchange/r46/dec26a/GPT_PREFLIGHT_REVIEW.md) · [Report builder](../../../scripts/r48_reports.py)
