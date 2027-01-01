# R50-TP293-cal-stream · Can a local demonstration return a causal reading in under 50 milliseconds?

**1. Question and registration.** Can a local demonstration return a causal reading in under 50 milliseconds? A completed 250 ms frame must agree with an independent prefix calculation.

**2. Sample and exclusions.** Synthetic signals and word timestamps, an opt-in authenticated ASGI application and CPU feature projection. 391 sequences of 20 frames each, then 100 sessions with 10 timed requests each.

**3. Calibration.** At most 1e-12 projection difference. Require p95 below 50 ms with no dropped frame and no channel label in the compiled instruction.

**4. Result.** **Fixture passed.** All prefixes matched. One call reached or exceeded 50 ms. The 95th percentile cleared the target.

| Max difference | Median ms | p95 ms | Dropped | Prompt leaks |
| --- | --- | --- | --- | --- |
| 0 | 3.0766 | 4.14627 | 0 | 0 |

**5. Competing explanations.** The test includes encoding, feature changes, projection and receipt of the whole event in memory. It excludes a real microphone, network, speech recognition and trained teacher inference.

**6. Engine decision.** Keep the stream behind explicit research opt-in. Both URLs serve the same unqualified fixture. Stress and body cues stay unavailable.

**7. Scope.** Only the timing mechanism passed. A simulated projection cannot validate a channel, assign a feeling or qualify a live reader.

[TP293-cal-stream.json](../../../docs/exchange/r50/jan01a/results/TP293-cal-stream.json) · [STAGE0.md](../../../docs/exchange/r50/jan01a/STAGE0.md) · [GPT_PREFLIGHT_REVIEW.md](../../../docs/exchange/r50/jan01a/GPT_PREFLIGHT_REVIEW.md) · [Report builder](../../../scripts/r48_reports.py)
