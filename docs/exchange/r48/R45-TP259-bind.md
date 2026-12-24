# R45-TP259-bind · Which annotated speech sides decode with verified source bytes?

**1. Question and registration.** Which annotated speech sides decode with verified source bytes? Pre-score audit.

**2. Sample and exclusions.** Seamless Interaction, RAVDESS and Hilton–Moser. Frozen TP245 paths and connected components. 1,652 sides. The first-party roster has 132 speakers in 27 connected components. 24 actors in RAVDESS.

**3. Calibration.** Binding only. No fitted effect, interval or hypothesis test.

**4. Result.** **Description.** All 1,652 indexed speech sides decoded. The first-party counts by fold are 208, 153, 40, 40 and 40.

| Check | Count |
| --- | --- |
| Float32 sides | 1652 |
| Third-party sides with annotation records | 1643 |
| First-party sides with annotation records | 481 |
| First-party annotated segments | 646 |
| 16-bit actor clips | 1440 |
| Hilton–Moser pairs | 404 |

**5. Competing explanations.** The packet anticipated 483 sides. Only 481 met the frozen index and annotation rules. SciPy skipped an ancillary WAV chunk. All sample formats and duplicate stereo checks passed.

**6. Engine decision.** The source clears the 350-side minimum. Check known effects first.

**7. Scope.** A side can have multiple annotations. File coverage alone says nothing about a voice classifier.

[TP259-bind.json](../../../docs/exchange/r45/dec23a/results/TP259-bind.json) · [REGISTRATION.md](../../../docs/exchange/r45/dec23a/REGISTRATION.md) · [GPT_PREFLIGHT_REVIEW.md](../../../docs/exchange/r45/dec23a/GPT_PREFLIGHT_REVIEW.md) · [Report builder](../../../scripts/r48_reports.py)
