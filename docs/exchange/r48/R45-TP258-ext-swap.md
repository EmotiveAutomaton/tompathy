# R45-TP258-ext-swap · How much of the shift difference follows the starting score?

**1. Question and registration.** How much of the shift difference follows the starting score? Exploratory. If only the starting scores matter, exchanging the fitted changes should contribute zero.

**2. Sample and exclusions.** Winning Arguments (Tan et al., 2016). Matched saved logits from TP258-in-domain and TP258-order, tied to TP258-ext-within by both file digests. 6,369 replies, 1,418 discussions and 3,901 writers. At least 11 writers in either outcome. Keep singleton predictions fixed.

**3. Calibration.** Both diagonal shift costs reproduced within 1e-10. Identical starting scores and identical changes separately gave zero contribution on constructed controls. Both terms sum to the observed difference. Intervals use 2,000 paired discussion resamples.

**4. Result.** **Description.** Averaging the two orders of replacement attributed .002285 nats [.001766, .002820] to the starting prediction. The fitted change accounted for a larger point estimate of .004066 nats [−.000591, .008446], with an interval spanning zero.

| Shift cost or contribution, nats per reply | Estimate | 95% low | 95% high |
| --- | --- | --- | --- |
| original | 0.006331971 | 0.00154632 | 0.011092 |
| replace starting score | 0.001771124 | -0.003118415 | 0.006284782 |
| replace change | -9.822591e-06 | -0.0002739884 | 0.0002448251 |
| adjusted | -1.9495e-05 | -0.0002768834 | 0.0002227388 |
| start contribution | 0.00228526 | 0.001765824 | 0.002820474 |
| change contribution | 0.004066206 | -0.0005911734 | 0.008445957 |

**5. Competing explanations.** Hold each additional logit fixed while exchanging the starting score, then exchange the added logit and retain the starting score. Both crossed sums are diagnostics. Rotate within each thread, averaging over all nonidentity shifts.

**6. Engine decision.** Changing the starting prediction accounts for part of the contraction. The size of the second contribution is uncertain. Preserve the original award and equal-cue comparisons.

**7. Scope.** Both fits changed their inputs and selected penalties. Separating them would require an independent, fixed-training comparison. This decomposition alone cannot assign causation to posting order.

[TP258-ext-swap.json](../../../docs/exchange/r45/dec23a/results/TP258-ext-swap.json) · [REGISTRATION.md](../../../docs/exchange/r45/dec23a/REGISTRATION.md) · [GPT_PREFLIGHT_REVIEW.md](../../../docs/exchange/r45/dec23a/GPT_PREFLIGHT_REVIEW.md) · [Report builder](../../../scripts/r48_reports.py)
