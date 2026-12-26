# R46-TP267-cal · Does the room test detect a conflict on the majority leader?

**1. Question and registration.** Does the room test detect a conflict on the majority leader? Recover planted effects and reject null advantages.

**2. Sample and exclusions.** Constructed controls from the registered Round 46 operators. 500 four-member rooms per panel. The candidate spread is 0.35.

**3. Calibration.** Require 180 at .35 and 170 at .30. At most 10 per null and 18 pooled in the first 200 panels. The larger reserve scales counts proportionally.

**4. Result.** **Description.** The calibration passed. The majority leader was index zero in 20.00% of planted rooms at .35 SD.

| Test | Condition order | Calls per 200 |
| --- | --- | --- |
| Null trials | Homogeneous, permuted | 0 / 0 |
| Planted trials | 0.20 / 0.30 / 0.35 / 0.55 SD | 199 / 200 / 200 / 200 |
| Seconds per panel bank | 200 panels per condition | 6.303 |

**5. Competing explanations.** A unanimous order cannot be overturned by multiplying a positive scale. The conflict arm measures separate amplification.

**6. Engine decision.** Keep the registered tests separate from their synthetic controls.

**7. Scope.** No observations from an evaluation fold enter the constructed effects.

[TP267-cal.json](../../../docs/exchange/r46/dec26a/results/TP267-cal.json) · [REGISTRATION.md](../../../docs/exchange/r46/dec26a/REGISTRATION.md) · [GPT_PREFLIGHT_REVIEW.md](../../../docs/exchange/r46/dec26a/GPT_PREFLIGHT_REVIEW.md) · [Report builder](../../../scripts/r48_reports.py)
