# R47-TP278-cal · Do named coordinates win when only the background changes?

**1. Question and registration.** Do named coordinates win when only the background changes? The named coordinates should help when only unrelated features rotate. They should lack a joint advantage on random directions.

**2. Sample and exclusions.** Constructed 384-dimensional responses with matched training support. Two sets of 200 panels and 10,000 single-coordinate shifts.

**3. Calibration.** Zero false wins against both controls together, 190 planted wins and maximum error below 1e-12.

**4. Result.** **Description.** The named model won all 200 planted comparisons against the 38 data-derived axes. It never beat both controls together in the null world.

| World | Rival | Positive estimates | Positive lower bounds |
| --- | --- | --- | --- |
| Random | 38 derived axes | 47 | 7 |
| Random | Full ridge | 0 | 0 |
| Rotated | 38 derived axes | 200 | 200 |
| Rotated | Full ridge | 200 | 200 |

**5. Competing explanations.** Independent coordinate changes left the orthogonal part fixed to within 2.22e-15. Maximum shift error was 2e-15.

**6. Engine decision.** The registered joint control passed. The stronger reading that each rival must tie or win every null panel fails. Seven intervals favored the named model over the derived axes alone.

**7. Scope.** These controls test numerical behavior. They establish no advantage on real transfers.

[TP278-cal.json](../../../docs/exchange/r47/dec28a/results/TP278-cal.json) · [REGISTRATION.md](../../../docs/exchange/r47/dec28a/REGISTRATION.md) · [GPT_PREFLIGHT_REVIEW.md](../../../docs/exchange/r47/dec28a/GPT_PREFLIGHT_REVIEW.md) · [Report builder](../../../scripts/r48_reports.py)
