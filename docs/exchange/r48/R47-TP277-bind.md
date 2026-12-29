# R47-TP277-bind · Can the saved speech features support a new calibration?

**1. Question and registration.** Can the saved speech features support a new calibration? Every cached array must match its original digest and have the expected shape.

**2. Sample and exclusions.** CREMA-D, RAVDESS speech and song, Hilton–Moser and Seamless. Separate restricted indexes were audited on the workstation. The original extraction contains 12,316 files. All restricted source measurements stay on the workstation.

**3. Calibration.** Check the ordered file hash chain, indexed digests, finite values and the dimensions of every saved array.

**4. Result.** **Description.** The complete inventory passed the consistency checks. No recording was decoded again.

| Original cache check | Observed |
| --- | --- |
| Files | 12316 |
| Dimensions | 13 × 3 × 768 |
| Acoustic columns | 26 |
| Raw audio decodes | 0 |

**5. Competing explanations.** An intact cache confirms the inputs, without establishing a link to conversational behavior.

**6. Engine decision.** Admit the constructed calibration. Keep the label and live checks sealed.

**7. Scope.** No outcome or speaker-level observation is reported.

[TP277-bind.json](../../../docs/exchange/r47/dec28a/results/TP277-bind.json) · [REGISTRATION.md](../../../docs/exchange/r47/dec28a/REGISTRATION.md) · [GPT_PREFLIGHT_REVIEW.md](../../../docs/exchange/r47/dec28a/GPT_PREFLIGHT_REVIEW.md) · [Report builder](../../../scripts/r48_reports.py)
