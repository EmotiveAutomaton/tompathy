# R46-TP268-ext-route · Does the comparison depend on skipping one draft?

**1. Question and registration.** Does the comparison depend on skipping one draft? If the proposed mechanism matters, changing this scoring choice can attenuate or reverse the contrast.

**2. Sample and exclusions.** Same complete menus as R46-TP268-signpost-turn1. The verified score matrix stays on Spark. All variants use the same prompts, rivals and resamples within this comparison. The table lists paired rows and connected groups.

**3. Calibration.** Minimum mean paired gain against the named rivals. Individual central 95% intervals and simultaneous bounds for the minimum use 2,000 whole-group resamples.

**4. Result.** **Description.** Discounted branch -0.00177 [-0.00781, +0.00483]. All tokens -0.00177 [-0.00781, +0.00483]. No charge -0.00339 [-0.00910, +0.00240]. Double charge -0.02752 [-0.03744, -0.01764].

| Endpoint | Rival | Rows | Groups | Proposed | Rival mean | Difference [95% interval] |
| --- | --- | --- | --- | --- | --- | --- |
| Discounted branch · net | questions only | 1098 | 1022 | 0.49527 | 0.49032 | +0.00495 [-0.00297, +0.01280] |
| Discounted branch · net | ordinary | 1098 | 1022 | 0.49527 | 0.49704 | -0.00177 [-0.00690, +0.00368] |
| Discounted branch · net | two full answers | 1098 | 1022 | 0.49527 | 0.42336 | +0.07191 [+0.06421, +0.07935] |
| All tokens · fullCost | questions only | 1098 | 1022 | 0.49527 | 0.49032 | +0.00495 [-0.00297, +0.01280] |
| All tokens · fullCost | ordinary | 1098 | 1022 | 0.49527 | 0.49704 | -0.00177 [-0.00690, +0.00368] |
| All tokens · fullCost | two full answers | 1098 | 1022 | 0.49527 | 0.42336 | +0.07191 [+0.06421, +0.07935] |
| No charge · worst | questions only | 1098 | 1022 | 0.58726 | 0.54983 | +0.03743 [+0.02883, +0.04579] |
| No charge · worst | ordinary | 1098 | 1022 | 0.58726 | 0.59065 | -0.00339 [-0.00811, +0.00155] |
| No charge · worst | two full answers | 1098 | 1022 | 0.58726 | 0.56896 | +0.01830 [+0.01106, +0.02539] |
| Double charge · doubleCost | questions only | 1098 | 1022 | 0.40328 | 0.43080 | -0.02752 [-0.03606, -0.01923] |
| Double charge · doubleCost | ordinary | 1098 | 1022 | 0.40328 | 0.40343 | -0.00015 [-0.00649, +0.00615] |
| Double charge · doubleCost | two full answers | 1098 | 1022 | 0.40328 | 0.27776 | +0.12553 [+0.11670, +0.13396] |

**5. Competing explanations.** Reading both answers can remove the apparent advantage of a compact route.

**6. Engine decision.** Keep this as a sensitivity check. It cannot replace the primary result.

**7. Scope.** The same model judgments enter every variant. There are no new human outcomes.

[TP268-ext-route.json](../../../docs/exchange/r46/dec26a/results/TP268-ext-route.json) · [REGISTRATION.md](../../../docs/exchange/r46/dec26a/REGISTRATION.md) · [GPT_PREFLIGHT_REVIEW.md](../../../docs/exchange/r46/dec26a/GPT_PREFLIGHT_REVIEW.md) · [Report builder](../../../scripts/r48_reports.py)
