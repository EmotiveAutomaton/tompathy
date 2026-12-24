# R45-TP258-order · Do learned features improve award prediction given identical access to reply order?

**1. Question and registration.** Do learned features improve award prediction given identical access to reply order? Giving all models posting order could reduce the gap. No new lead test.

**2. Sample and exclusions.** Winning Arguments, Tan et al. (2016). See docs/exchange/r45/dec23a/ORDER_PLAN.md. 6,369 replies by 3,901 writers across 1,418 threads, in five thread-disjoint folds. At least 11 writers in both outcomes.

**3. Calibration.** TP258-cal returned 0/100 null calls for full and hybrid, 100/100 shift recoveries and 100/100 medium signals. Independent solver discrepancy 5.19e-9 exceeds 1e-10. Baseline predictions matched exactly in all five folds. Intervals use 2,000 paired whole-thread draws.

**4. Result.** **Description.** The largest gain was 0.000175 nats per reply for scores plus residual. Every interval includes zero.

| Addition to plain cues | Gain in nats per reply | 95% low | 95% high |
| --- | --- | --- | --- |
| 38 scores | 0.0001426 | -0.00012339 | 0.00041021 |
| Scores and residual | 0.00017481 | -0.00023044 | 0.00057549 |
| Leading 38 directions | 5.443e-05 | -0.00040836 | 0.00053126 |
| Full vector | 2.582e-05 | -0.00024586 | 0.00030563 |
| Hybrid versus scores | 3.221e-05 | -0.00022326 | 0.00030947 |

**5. Competing explanations.** The original comparison gave only the simple model access to length, posting order and courtesy. All models now receive all three. Training-side validation could exclude extra inputs.

**6. Engine decision.** No addition clears 0.005 nats with a positive lower bound. Keep TP258-in-domain on file and leave the residual unnamed.

**7. Scope.** This exploratory check uses the same threads that suggested it and cannot establish transfer to another forum.

[TP258-order.json](../../../docs/exchange/r45/dec23a/results/TP258-order.json) · [REGISTRATION.md](../../../docs/exchange/r45/dec23a/REGISTRATION.md) · [GPT_PREFLIGHT_REVIEW.md](../../../docs/exchange/r45/dec23a/GPT_PREFLIGHT_REVIEW.md) · [Report builder](../../../scripts/r48_reports.py)
