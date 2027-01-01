# R50-TP292-cal · Can the support test distinguish chords from smooth clouds?

**1. Question and registration.** Can the support test distinguish chords from smooth clouds? Check both even and odd dimension.

**2. Sample and exclusions.** Synthetic positive coordinates with a random compatibility graph. At each dimension use 200 full, 200 four-factor plus residual, and 200 planted panels.

**3. Calibration.** Allow 10 false calls per null and 18 combined. Require 185 recoveries against both sets of 39 draws.

**4. Result.** **Calibration passed.** Both dimensions recovered 200 planted panels without a false call.

| K | Full null | Four-factor null | Planted |
| --- | --- | --- | --- |
| 10 | 0 | 0 | 200 |
| 13 | 0 | 0 | 200 |

**5. Competing explanations.** Known coordinates remove search and tuning error. A discovery algorithm may succeed less often.

**6. Engine decision.** Retain the selected-search qualification before making an empirical support claim.

**7. Scope.** The check uses no held human response. It cannot establish an effect on people.

[TP292-cal.json](../../../docs/exchange/r50/jan01a/results/TP292-cal.json) · [STAGE0.md](../../../docs/exchange/r50/jan01a/STAGE0.md) · [GPT_PREFLIGHT_REVIEW.md](../../../docs/exchange/r50/jan01a/GPT_PREFLIGHT_REVIEW.md) · [Report builder](../../../scripts/r48_reports.py)
