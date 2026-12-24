# R45-TP260-bind · Do all four audio transports preserve the fixture?

**1. Question and registration.** Do all four audio transports preserve the fixture? Pre-score audit.

**2. Sample and exclusions.** Generated sine wave, 48 kHz. Four made encodings, no people.

**3. Calibration.** Binding only. No fitted effect, interval or hypothesis test.

**4. Result.** **Description.** Float and PCM, mono and duplicated stereo all stayed within one PCM step.

| Format | Decoded |
| --- | --- |
| float32-duplicate | yes |
| float32 | yes |
| int16-duplicate | yes |
| int16 | yes |

**5. Competing explanations.** Raw integer scale and independent stereo channels can distort the signal.

**6. Engine decision.** Use 250 ms chunks for future-replacement tests.

**7. Scope.** The sample transport test contains no speech.

[TP260-bind.json](../../../docs/exchange/r45/dec23a/results/TP260-bind.json) · [REGISTRATION.md](../../../docs/exchange/r45/dec23a/REGISTRATION.md) · [GPT_PREFLIGHT_REVIEW.md](../../../docs/exchange/r45/dec23a/GPT_PREFLIGHT_REVIEW.md) · [Report builder](../../../scripts/r48_reports.py)
