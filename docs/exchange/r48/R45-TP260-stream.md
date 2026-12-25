# R45-TP260-stream · How quickly does a synthetic voice frame reach the in-process client?

**1. Question and registration.** How quickly does a synthetic voice frame reach the in-process client? Expect byte-identical repeated and batched streams, causal prefixes and a synthetic p95 below 50 ms.

**2. Sample and exclusions.** Opt-in local FastAPI research route. One 250 ms frame per request, from JSON request encoding through receipt of the last event byte. No listener or microphone. 100 deterministic three-second sessions, 50 per audio format at 16 kHz. All 1,200 warm frame timings retained. Synthetic data with no participants.

**3. Calibration.** Signed 16-bit and float32 fixtures passed. TP260-cal had zero prefix changes and 2/200 joint sham calls, with 12/200 from rotation alone. Rechecked the timing archive hash, session shape, byte comparisons and every displayed percentile. No independent human recovery claim.

**4. Result.** **Engineering.** The pooled 95th percentile was 3.425 ms [3.316, 3.544] across 2,000 whole-session resamples. All incremental replays matched the original event bytes and matched one-request batches. None of 100 future changes altered an earlier event. Every altered suffix changed.

| Audio format | Frames | Median ms | 95th percentile ms | 99th percentile ms |
| --- | --- | --- | --- | --- |
| s16le | 600 | 2.2087 | 3.546165 | 4.242979 |
| f32le | 600 | 2.21665 | 3.33515 | 3.84531 |
| pooled | 1200 | 2.21135 | 3.42537 | 4.173536 |

**5. Competing explanations.** The earlier signal-only timing excluded validation, request routing and response handling. These sessions cover the in-memory transport with cue extraction.

**6. Engine decision.** The measured path was below the 50 ms reference. Keep the full learned timing target and real-speaker specificity open as separate, unqualified questions.

**7. Scope.** No physical capture, network, recognition, rendering, learned projection or real speaker outcome was measured.

[TP260-stream.json](../../../docs/exchange/r45/dec23a/results/TP260-stream.json) · [REGISTRATION.md](../../../docs/exchange/r45/dec23a/REGISTRATION.md) · [GPT_PREFLIGHT_REVIEW.md](../../../docs/exchange/r45/dec23a/GPT_PREFLIGHT_REVIEW.md) · [Report builder](../../../scripts/r48_reports.py)
