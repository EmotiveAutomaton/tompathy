# R50-TP296-cal-W · Can the grouped loss comparison recover an added partner signal?

**1. Question and registration.** Can the grouped loss comparison recover an added partner signal? Both primary comparisons must improve.

**2. Sample and exclusions.** Constructed continuous cluster means. The simulation preserves declared row counts and standardizes the response scale. Each layout has 200 permutations, 200 surface and approval confounds, and 200 planted cases.

**3. Calibration.** At most 10 false calls per null and 18 combined. Require 185 recoveries per layout.

**4. Result.** **Calibration passed.** Every synthetic layout passed the grouped comparison.

| Layout | Rows | Groups | Permuted | Confound | Recovered |
| --- | --- | --- | --- | --- | --- |
| awry-cmv | 2568 | 2568 | 0 | 0 | 200 |
| awry-wiki | 1714 | 1714 | 0 | 0 | 200 |
| casino | 1680 | 840 | 0 | 0 | 200 |
| casino-deal | 389 | 389 | 0 | 0 | 200 |
| habermas | 446 | 446 | 0 | 0 | 200 |
| multipico | 94342 | 506 | 0 | 0 | 200 |

**5. Competing explanations.** These are Gaussian loss controls. Group sizes outside Cheng are designed. A real connected component or skewed binary response may change the comparison.

**6. Engine decision.** Keep the real connectivity and endpoint checks separate. The equal-rank lexical control is secondary.

**7. Scope.** Cheng uses participant units within four fixed scenario folds. Counts in other rows describe simulations only. The check uses no held human response. It cannot establish an effect on people.

[TP296-cal-W.json](../../../docs/exchange/r50/jan01a/results/TP296-cal-W.json) · [STAGE0.md](../../../docs/exchange/r50/jan01a/STAGE0.md) · [GPT_PREFLIGHT_REVIEW.md](../../../docs/exchange/r50/jan01a/GPT_PREFLIGHT_REVIEW.md) · [Report builder](../../../scripts/r48_reports.py)
