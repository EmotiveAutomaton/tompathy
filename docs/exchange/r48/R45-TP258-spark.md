# R45-TP258-spark · Can Spark expose hidden states offline on CPU?

**1. Question and registration.** Can Spark expose hidden states offline on CPU? Pre-score audit.

**2. Sample and exclusions.** Local MiniLM on an invented sentence. One cold and two warm passes. No participants.

**3. Calibration.** Binding only. No fitted effect, interval or hypothesis test.

**4. Result.** **Description.** All three last-layer arrays have identical byte digests.

| Layers | Width | Load s | Cold ms | Warm ms |
| --- | --- | --- | --- | --- |
| 6 | 384 | 0.5687234 | 77.48214 | [24.16028, 22.93097] |

**5. Competing explanations.** A forward pass excludes pooling, downstream heads and queue overhead.

**6. Engine decision.** Keep the model pinned and require the full head inventory.

**7. Scope.** One short fixture does not estimate throughput on long inputs.

[TP258-spark.json](../../../docs/exchange/r45/dec23a/results/TP258-spark.json) · [REGISTRATION.md](../../../docs/exchange/r45/dec23a/REGISTRATION.md) · [GPT_PREFLIGHT_REVIEW.md](../../../docs/exchange/r45/dec23a/GPT_PREFLIGHT_REVIEW.md) · [Report builder](../../../scripts/r48_reports.py)
