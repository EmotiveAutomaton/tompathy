# TP287 · how to check a live frame

This specifies verification before a live test. It makes no change to the serving defaults. The existing cue counter cannot qualify as the calibrated reader.

## Entry

Require the [learned controls and unselected speech test](TEMPORAL.md), the released [projection](PROJECTION.md) and verified identity of the prospective reader. A failed control, missing evidence or unresolved comparison keeps the corresponding test closed. A supported discrete route and a continuous fallback have different meanings. Never label a continuous result a successful discrete model.

A live reader may use only samples already delivered, the speaker's running prefix and words already complete. No offline bidirectional state, recorded future normalizer, cached embedding in place of the text encoder, or precomputed acoustic forecast is an input. The [resampling margin](CLOCK.md) protects offline joins. It cannot establish that a streaming implementation is causal.

## Two separate timing samples

* Take 7,820 consecutive quarter-second steps across short Seamless excerpts in the held component folds. Use 391 sides, 20 steps each. Include every component at least once. Freeze the roster before timing, preserve any shortage, and count steps with completed words separately. Do not borrow neighboring future words. Use an independent stream state per excerpt.
* Also use 100 constructed 12-step microphone streams, split evenly between the two accepted sample formats. Include words at every step. Keep those timings separate from Seamless.

Use the authenticated loopback interface in process, one request for one frame. Measure from before request serialization until receipt of the complete event, including decoding, both feature paths, prompt assembly and event serialization. No division of a batch time by its frame count. Model loading, microphone capture and network travel are outside this local measurement. Record the median, 95th percentile, maximum and number of frames at or above 50 ms for each sample. Report the word-bearing subset separately. Require the 95th percentile strictly below 50 ms for each full sample. Never pool the two to rescue a miss.

## Causality and output verification

Require each response to match its clock, route, fold-specific reader digest and dimension. Check that the event contains the vocal state, transcript state when available, two-dimensional display positions, need readings and an operational prompt. Validate all numeric values. Preserve the evidence privately.

Repeat each sequence with a fresh state, submit it as one batch, and change the audio and words strictly after a chosen cut. The unchanged prefix must agree across incremental calls, batch boundaries and changed suffixes to an absolute tolerance of 1e−12. Compare the entire payload, including captions and prompts. Require a detectable change in the altered suffix to rule out an unresponsive fixture. Keep duplicate and perturbed calls outside the timing samples.

A successful verifier fixture establishes only that these checks detect the tested faults. A real result requires a signed run of the complete reader, source and timing receipts and verified release. The partner prediction test and the five primary decisions remain separate.
