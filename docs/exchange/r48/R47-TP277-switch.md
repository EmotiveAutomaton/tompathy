# R47-TP277-switch · Does persistence improve prediction of the next acoustic frame?

**1. Question and registration.** Does persistence improve prediction of the next acoustic frame? An acoustic state may persist between adjacent quarter-second windows.

**2. Sample and exclusions.** CREMA-D and RAVDESS speech and song. Same actors remain together. No emotion labels. First 22 acoustic measurements per frame. Reset the hidden state at every clip boundary.

**3. Calibration.** Unlabelled description after the supervised control miss. Choose 6–22 emission states and four persistence settings on development actors. Compare the same emissions with and without memory on separate test actors.

**4. Result.** **Description.** The gain was clear on RAVDESS. The interval included zero on CREMA-D. Both sets selected 22 states at the search boundary in every fold.

| Set | Actors | Clips | Frames | Gain in nats per frame | 95% low | 95% high |
| --- | --- | --- | --- | --- | --- | --- |
| crema | 91 | 7404 | 71892 | 0.003766 | -0.007839 | 0.016897 |
| ravdess | 24 | 2452 | 38948 | 0.250257 | 0.208205 | 0.293088 |

**5. Competing explanations.** Temporal continuity may reflect articulation, music or recording conditions. Boundary selection prevents an inference about the number of states.

**6. Engine decision.** Keep this as an offline description. No live permission follows.

**7. Scope.** Each actor counts equally. The bands use 2,000 resamples of whole actors. The switch model describes acoustic observations only.

[TP277-switch.json](../../../docs/exchange/r47/dec28a/results/TP277-switch.json) · [REGISTRATION.md](../../../docs/exchange/r47/dec28a/REGISTRATION.md) · [GPT_PREFLIGHT_REVIEW.md](../../../docs/exchange/r47/dec28a/GPT_PREFLIGHT_REVIEW.md) · [Report builder](../../../scripts/r48_reports.py)
