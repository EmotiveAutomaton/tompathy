# R50-TP293-live · Can a causal acoustic predictor match speech trajectories within the streaming limit?

**1. Question and registration.** Can a causal acoustic predictor match speech trajectories within the streaming limit? The causal path must run below 50 ms p95, match the independent prefix calculation within 1e-12 and drop no frames. Measure fidelity separately against the training mean.

**2. Sample and exclusions.** Saved quarter-second speech features. A separate timing trial used synthetic PCM in the authenticated in-process service. 4,982 held closing quarters from 26 independent groups. Timing used 1,000 frames. Prefix agreement used 7,820 checks.

**3. Calibration.** Both routes met the timing target. The causal predictor lost to the training mean on both measures at both sizes. Positive gains would favor the predictor.

**4. Result.** **Description.** UnderToMs and HUD took 3.826 and 3.879 ms p95, with zero dropped frames and zero leaks. Maximum numerical discrepancy was 7.22e-16.

| Directions | Measure | Gain | Group 95% interval |
| --- | --- | --- | --- |
| 10 | KL reduction | -0.023759 | [-0.036912, -0.009348] |
| 10 | cosine gain | -0.014058 | [-0.021519, -0.006051] |
| 13 | KL reduction | -0.023889 | [-0.031241, -0.007870] |
| 13 | cosine gain | -0.014199 | [-0.017435, -0.009732] |

**5. Competing explanations.** Predict only from the current quarter and its preceding difference. Training and evaluation hold connected speakers together. Intervals resample whole groups 2,000 times.

**6. Engine decision.** Keep the fitted path disabled. The two routes can process these requests quickly, but the acoustic estimates do not recover the offline trajectories reliably.

**7. Scope.** One local stream with synthetic audio cannot establish live accuracy, concurrent throughput or named emotional readings.

[TP293-live.json](../../../docs/exchange/r50/jan01a/results/TP293-live.json) · [REGISTRATION.md](../../../docs/exchange/r50/jan01a/REGISTRATION.md) · [SPEECH_SELECTION.md](../../../docs/exchange/r50/jan01a/SPEECH_SELECTION.md) · [STAGE0_QUALIFICATION.md](../../../docs/exchange/r50/jan01a/STAGE0_QUALIFICATION.md) · [TP293_ESTIMAND.md](../../../docs/exchange/r50/jan01a/TP293_ESTIMAND.md) · [DUAL_CLOCK.md](../../../docs/exchange/r50/jan01a/DUAL_CLOCK.md) · [PARTNER_SCORE.md](../../../docs/exchange/r50/jan01a/PARTNER_SCORE.md) · [STREAM_TRANSFER.md](../../../docs/exchange/r50/jan01a/STREAM_TRANSFER.md) · [Report builder](../../../scripts/r48_reports.py)
