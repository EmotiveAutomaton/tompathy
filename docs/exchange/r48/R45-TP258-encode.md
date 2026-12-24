# R45-TP258-encode · Does each reply have six hidden layers and ten channel scores?

**1. Question and registration.** Does each reply have six hidden layers and ten channel scores? The same input should give the same vector within numerical tolerance.

**2. Sample and exclusions.** Winning Arguments, Tan et al. (2016). Local MiniLM from safetensors. 6,369 replies in 1,418 threads on Spark CPU. Six 384-wide layers and ten channel outputs per reply.

**3. Calibration.** Require exact roster, pinned weights and a maximum first-row difference below 0.0001.

**4. Result.** **Description.** All saved arrays were finite and in roster order. The first vector matched its separate forward pass.

| Replies | Threads | Batches | First-row batch difference |
| --- | --- | --- | --- |
| 6369 | 1418 | 200 | 0 |

**5. Competing explanations.** This is a cache check. It provides no test of transfer across corpora.

**6. Engine decision.** Keep the arrays private and preserve the grouped split. Complete the other heads before testing the entire representation.

**7. Scope.** No learned improvement or causal interpretation follows.

[TP258-encode.json](../../../docs/exchange/r45/dec23a/results/TP258-encode.json) · [REGISTRATION.md](../../../docs/exchange/r45/dec23a/REGISTRATION.md) · [GPT_PREFLIGHT_REVIEW.md](../../../docs/exchange/r45/dec23a/GPT_PREFLIGHT_REVIEW.md) · [Report builder](../../../scripts/r48_reports.py)
