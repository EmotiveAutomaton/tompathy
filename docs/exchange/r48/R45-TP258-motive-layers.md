# R45-TP258-motive-layers · Are all three motive encoders ready on the same Wikipedia pairs?

**1. Question and registration.** Are all three motive encoders ready on the same Wikipedia pairs? Require exact pair alignment and less than .001 maximum first-item discrepancy.

**2. Sample and exclusions.** Conversations Gone Awry, Wikipedia (Zhang et al., 2018). Three pinned local RoBERTa classifiers with no task tuning. 3,428 opening exchanges in 1,714 matched pairs. The roster audit counted 4,566 speaker keys with at least 2,768 per outcome. 652 speakers cross folds.

**3. Calibration.** All 1,287 cache files passed ordered digest, model, shape and identifier checks. The three first-item discrepancies were zero. This inventory has no fitted effect, calibration call or sampling interval.

**4. Result.** **Description.** Every batch had finite values and the same ordered conversation keys as the original MiniLM input. The cache adds 72 layers to the original 74.

| Encoder | Layers | Width | Batches | Seconds | First row difference |
| --- | --- | --- | --- | --- | --- |
| achievement | 24 | 1024 | 429 | 3349.38 | 0 |
| affiliation | 24 | 1024 | 429 | 3660.22 | 0 |
| power | 24 | 1024 | 429 | 4082.79 | 0 |

**5. Competing explanations.** A second check compared the first item in a separate forward pass to its value in the first batch for each encoder.

**6. Engine decision.** Use all 146 layers for the paired comparison. Keep each encoder separate.

**7. Scope.** An available representation alone gives no estimate of motive or of real-world prediction.

[TP258-motive-layers.json](../../../docs/exchange/r45/dec23a/results/TP258-motive-layers.json) · [REGISTRATION.md](../../../docs/exchange/r45/dec23a/REGISTRATION.md) · [GPT_PREFLIGHT_REVIEW.md](../../../docs/exchange/r45/dec23a/GPT_PREFLIGHT_REVIEW.md) · [Report builder](../../../scripts/r48_reports.py)
