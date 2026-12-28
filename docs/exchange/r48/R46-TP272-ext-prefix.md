# R46-TP272-ext-prefix · Can a change to later input alter an earlier display frame?

**1. Question and registration.** Can a change to later input alter an earlier display frame? Changing only the future should leave earlier events unchanged.

**2. Sample and exclusions.** Deterministic constructed streams with 250 ms frames. Vary future words, audio and both together, or truncate at the cut. 200 streams of 20 frames. Each stream uses one of 19 cut positions.

**3. Calibration.** Require identical event bytes, two-second waveform windows and token history up to the cut. This is an exact implementation check with no statistical interval.

**4. Result.** **Description.** No earlier frame changed in 7,820 checks. All 6,135 later frames changed under the three perturbations.

| Check | Frame comparisons | Changes |
| --- | --- | --- |
| Through cut including truncation | 7820 | 0 |
| After cut excluding truncation | 6135 | 6135 |

**5. Competing explanations.** A constant emitter could appear to respect the boundary. Requiring changes after each cut tests that explanation.

**6. Engine decision.** Keep the frame writer for research. The voice gate stays closed.

**7. Scope.** This constructed test covers the writer and window logic. It measures neither latency nor a learned reader. Repeated frames within a stream are dependent.

[TP272-ext-prefix.json](../../../docs/exchange/r46/dec26a/results/TP272-ext-prefix.json) · [REGISTRATION.md](../../../docs/exchange/r46/dec26a/REGISTRATION.md) · [GPT_PREFLIGHT_REVIEW.md](../../../docs/exchange/r46/dec26a/GPT_PREFLIGHT_REVIEW.md) · [Report builder](../../../scripts/r48_reports.py)
