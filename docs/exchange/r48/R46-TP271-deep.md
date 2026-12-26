# R46-TP271-deep · Can calibrated room interactions improve a prediction only when informative?

**1. Question and registration.** Can calibrated room interactions improve a prediction only when informative? Recover planted effects and reject null advantages.

**2. Sample and exclusions.** Constructed controls from the registered Round 46 operators. 16,000 constructed observations per panel with three training folds and a disjoint validation panel.

**3. Calibration.** Require 185 at .35, 170 at .30 and mean style-null calibration error below .03. At most 10 per null and 18 pooled in the first 200 panels. The larger reserve scales counts proportionally.

**4. Result.** **Description.** The calibration passed. Mean calibration error was 0.01752.

| Test | Condition order | Calls per 1000 |
| --- | --- | --- |
| Null trials | Solo truth, clustered style | 0 / 0 |
| Planted trials | 0.20 / 0.30 / 0.35 SD | 230 / 997 / 1000 |
| Seconds per panel bank | 1000 panels per condition | 685.326 |

**5. Competing explanations.** The synthetic interaction is known. The human room features still need independent anchors.

**6. Engine decision.** Reserve diagnostics only. Keep the original 200-panel decision.

**7. Scope.** No observations from an evaluation fold enter the constructed effects.

[TP271-deep.json](../../../docs/exchange/r46/dec26a/results/TP271-deep.json) · [REGISTRATION.md](../../../docs/exchange/r46/dec26a/REGISTRATION.md) · [GPT_PREFLIGHT_REVIEW.md](../../../docs/exchange/r46/dec26a/GPT_PREFLIGHT_REVIEW.md) · [Report builder](../../../scripts/r48_reports.py)
