# R49-TP290-cal · Can independent scenarios and speech weights support calibration?

**1. Question and registration.** Can independent scenarios and speech weights support calibration? Verify group count, leakage and label swaps before evaluation.

**2. Sample and exclusions.** Verified TP290-ext-scenario receipt. The run date and duration refer to the parent check. Study 3 has 800 complete rows and 792 distinct normalized texts.

**3. Calibration.** Study 3 has four scenario groups against 50 required. No speech projection passed the learning gate.

**4. Result.** **Withheld.** The four scenario groups collapse to one when repeated prompts connect them.

| Check | Finding |
| --- | --- |
| Scenario groups | 4 |
| Smallest group | 198 |
| Groups after bridging | 1 |
| Speech projection | Unavailable |

**5. Competing explanations.** Distinct prompt strings can repeat the same scenario. Treating them as independent would overstate precision.

**6. Engine decision.** Retain the scenario count. The projection leakage and swap checks stayed unrun.

**7. Scope.** Dependency decision only. This row adds no observations or independent effect estimate.

[TP290-cal.json](../../../docs/exchange/r49/dec30a/results/TP290-cal.json) · [REGISTRATION.md](../../../docs/exchange/r49/dec30a/REGISTRATION.md) · [GPT_PREFLIGHT_REVIEW.md](../../../docs/exchange/r49/dec30a/GPT_PREFLIGHT_REVIEW.md) · [Report builder](../../../scripts/r48_reports.py)
