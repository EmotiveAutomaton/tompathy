# R46-TP272-cal · Can future samples change an earlier frame?

**1. Question and registration.** Can future samples change an earlier frame? Recover planted effects and reject null advantages.

**2. Sample and exclusions.** Constructed controls from the registered Round 46 operators. 64 synthetic calls per alignment panel. Separate audio and token prefix comparisons run every 250 ms.

**3. Calibration.** Require prefix deviation below 1e-7 and at most ten false calls per null. At most 10 per null and 18 pooled in the first 200 panels. The larger reserve scales counts proportionally.

**4. Result.** **Description.** The calibration passed. Maximum measured prefix discrepancy was 0.

| Test | Condition order | Calls per 200 |
| --- | --- | --- |
| Null trials | Yoked, shifted | 0 / 0 |
| Planted trials | 0.25 SD | 200 |
| Seconds per panel bank | 200 panels per condition | 2.423 |

**5. Competing explanations.** A successful prefix operator check does not establish the speed or specificity of learned heads.

**6. Engine decision.** Keep the registered tests separate from their synthetic controls.

**7. Scope.** No observations from an evaluation fold enter the constructed effects.

[TP272-cal.json](../../../docs/exchange/r46/dec26a/results/TP272-cal.json) · [REGISTRATION.md](../../../docs/exchange/r46/dec26a/REGISTRATION.md) · [GPT_PREFLIGHT_REVIEW.md](../../../docs/exchange/r46/dec26a/GPT_PREFLIGHT_REVIEW.md) · [Report builder](../../../scripts/r48_reports.py)
