# R46-TP268-deep · Can the routing test detect competing priorities?

**1. Question and registration.** Can the routing test detect competing priorities? Recover planted effects and reject null advantages.

**2. Sample and exclusions.** Constructed controls from the registered Round 46 operators. 800 constructed prompts per panel. The factual screen uses 100 additional held-out PRISM prompts.

**3. Calibration.** Require 180 at each dose and 85 direct factual answers. At most 10 per null and 18 pooled in the first 200 panels. The larger reserve scales counts proportionally.

**4. Result.** **Description.** The calibration passed. The maximum simulated position difference was 0.0026.

| Test | Condition order | Calls per 1000 |
| --- | --- | --- |
| Null trials | Display order, label permutation | 1 / 1 |
| Planted trials | 0.25 / 0.45 SD | 1000 / 1000 |
| Seconds per panel bank | 1000 panels per condition | 3.054 |

**5. Competing explanations.** The simulated position check cannot replace the blinded real-order check.

**6. Engine decision.** Reserve diagnostics only. Keep the original 200-panel decision.

**7. Scope.** No observations from an evaluation fold enter the constructed effects.

[TP268-deep.json](../../../docs/exchange/r46/dec26a/results/TP268-deep.json) · [REGISTRATION.md](../../../docs/exchange/r46/dec26a/REGISTRATION.md) · [GPT_PREFLIGHT_REVIEW.md](../../../docs/exchange/r46/dec26a/GPT_PREFLIGHT_REVIEW.md) · [Report builder](../../../scripts/r48_reports.py)
