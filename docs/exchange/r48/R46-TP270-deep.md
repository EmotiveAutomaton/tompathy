# R46-TP270-deep · Can the audio test recover both voice signal and basin count?

**1. Question and registration.** Can the audio test recover both voice signal and basin count? Recover planted effects and reject null advantages.

**2. Sample and exclusions.** Constructed controls from the registered Round 46 operators. 2,400 grouped voice observations and 900 ten-dimensional observations per constructed geometry.

**3. Calibration.** Require 185 voice recoveries and 170 basin recoveries. At most eight false voice calls. At most 10 per null and 18 pooled in the first 200 panels. The larger reserve scales counts proportionally.

**4. Result.** **Description.** The calibration missed its predeclared threshold. The smooth continuum and the planted mixture were scored without prewhitening.

| Test | Condition order | Calls per 1000 |
| --- | --- | --- |
| Null trials | Pitch and gain nuisance, smooth continuum | 3 / 5 |
| Planted trials | Voice at 0.25 SD / number of basins within one | 641 / 954 |
| Seconds per panel bank | 1000 panels per condition | 220.576 |

**5. Competing explanations.** Mixture recovery does not measure internal states. The voice test also needs sufficient sensitivity.

**6. Engine decision.** Reserve diagnostics only. Keep the original 200-panel decision.

**7. Scope.** No observations from an evaluation fold enter the constructed effects.

[TP270-deep.json](../../../docs/exchange/r46/dec26a/results/TP270-deep.json) · [REGISTRATION.md](../../../docs/exchange/r46/dec26a/REGISTRATION.md) · [GPT_PREFLIGHT_REVIEW.md](../../../docs/exchange/r46/dec26a/GPT_PREFLIGHT_REVIEW.md) · [Report builder](../../../scripts/r48_reports.py)
