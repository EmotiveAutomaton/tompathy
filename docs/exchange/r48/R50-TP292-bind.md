# R50-TP292-bind · Do the saved speech indexes match the extraction proof?

**1. Question and registration.** Do the saved speech indexes match the extraction proof? Reuse every full quarter second.

**2. Sample and exclusions.** Eight workstation indexes, with song kept separate. 23,197 recordings. Partial final ticks stay out.

**3. Calibration.** Compare the ordered chain of indexed hashes with the verified extraction and compare file counts.

**4. Result.** **Description.** All 2,382,706 intervals are indexed. No audio or WavLM feature was extracted again.

| Panel | Files | Quarter seconds |
| --- | --- | --- |
| C3 | 1085 | 3379 |
| C3b | 6996 | 111542 |
| care | 808 | 64464 |
| crema | 7404 | 71892 |
| seamless | 1652 | 2070861 |
| song | 1012 | 18336 |
| speech | 1440 | 20612 |
| tess | 2800 | 21620 |

**5. Competing explanations.** A matching index cannot detect later changes to a feature file. Check each payload hash before consumption.

**6. Engine decision.** Use the original order and retain the external word holdout.

**7. Scope.** Cached bidirectional representations cannot qualify a causal stream.

[TP292-bind.json](../../../docs/exchange/r50/jan01a/results/TP292-bind.json) · [STAGE0.md](../../../docs/exchange/r50/jan01a/STAGE0.md) · [GPT_PREFLIGHT_REVIEW.md](../../../docs/exchange/r50/jan01a/GPT_PREFLIGHT_REVIEW.md) · [Report builder](../../../scripts/r48_reports.py)
