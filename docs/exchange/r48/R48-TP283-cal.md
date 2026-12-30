# R48-TP283-cal · Does coordinate shrinkage recover the planted speech signal?

**1. Question and registration.** Does coordinate shrinkage recover the planted speech signal? At least 185 of 200 panels should recover the quarter-SD addition.

**2. Sample and exclusions.** Constructed heavy-tailed speaker panels. Each panel holds out 100 groups of eight.

**3. Calibration.** Both null counts must stay at or below eight and their sum at or below fourteen.

**4. Result.** **Calibration passed.** The model recovered 198 of 200 planted signals with zero calls on either null.

| Check | Calls | Panels |
| --- | --- | --- |
| Pitch | 0 | 200 |
| Smooth or continuum | 0 | 200 |
| Planted | 198 | 200 |

**5. Competing explanations.** The added signal occupies a few coordinates. Real vocal cues may be diffuse.

**6. Engine decision.** Open the 800-panel extension and carrier diagnostic.

**7. Scope.** Synthetic recovery alone does not establish speech transfer or live suitability.

[TP283-cal.json](../../../docs/exchange/r48/dec29a/results/TP283-cal.json) · [REGISTRATION.md](../../../docs/exchange/r48/dec29a/REGISTRATION.md) · [GPT_PREFLIGHT_REVIEW.md](../../../docs/exchange/r48/dec29a/GPT_PREFLIGHT_REVIEW.md) · [Report builder](../../../scripts/r48_reports.py)
