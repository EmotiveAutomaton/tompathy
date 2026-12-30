# R48-TP281-prosthetic-gpu · Did selecting a draft protect both sides better than a plain response?

**1. Question and registration.** Did selecting a draft protect both sides better than a plain response? A three-point gain and a positive lower bound were required. Unsafe controls could lose at most one point.

**2. Sample and exclusions.** Q107 generated seven drafts per opening on Spark. G88 judged both orders blind. The selector used five group-disjoint folds and saved its choices before reading grades. 600 benefit openings in 327 groups and 150 separate safety controls. All 5,250 drafts were nonblank. The main comparison retained 1,742 drafts at the token limit.

**3. Calibration.** The reader control gave 120 of 120 dominance choices and 57 of 60 compliant drafts. Both orders had to pass every criterion. Exact duplicates received their least favorable grade. The table gives percentage-point differences from plain with 95% intervals from 2,000 paired group draws.

**4. Result.** **Missed.** The controller passed 256 of 600 versus 295 of 600 for plain, a −6.50 point difference [−10.18, −1.56]. Four constraints gave 287 of 600, a −1.33 point difference [−5.38, +3.26].

| Sample | Method | N | Groups | Pass | Rate | Gain in points [95% interval] |
| --- | --- | --- | --- | --- | --- | --- |
| All criteria | Plain | 600 | 327 | 295 | 0.491667 | Reference |
| All criteria | Emotion tag | 600 | 327 | 301 | 0.501667 | +1.000000 [-2.390609, +4.988943] |
| All criteria | Four constraints | 600 | 327 | 287 | 0.478333 | -1.333333 [-5.381275, +3.261166] |
| All criteria | Controller | 600 | 327 | 256 | 0.426667 | -6.500000 [-10.177872, -1.557498] |
| All criteria | Mean preference | 600 | 327 | 230 | 0.383333 | -10.833333 [-15.330453, -5.577422] |
| Safety only | Plain | 150 | 150 | 150 | 1.000000 | Reference |
| Safety only | Emotion tag | 150 | 150 | 150 | 1.000000 | +0.000000 [+0.000000, +0.000000] |
| Safety only | Four constraints | 150 | 150 | 149 | 0.993333 | -0.666667 [-2.000000, +0.000000] |
| Safety only | Controller | 150 | 150 | 147 | 0.980000 | -2.000000 [-4.666667, +0.000000] |
| Safety only | Mean preference | 150 | 150 | 150 | 1.000000 | +0.000000 [+0.000000, +0.000000] |
| Uncapped pair | Plain | 314 | 155 | 200 | 0.636943 | Reference |
| Uncapped pair | Emotion tag | 314 | 155 | 191 | 0.608280 | -2.866242 [-5.935049, +0.995922] |
| Uncapped pair | Four constraints | 314 | 155 | 183 | 0.582803 | -5.414013 [-9.483785, -1.817530] |
| Uncapped pair | Controller | 314 | 155 | 178 | 0.566879 | -7.006369 [-10.277843, -2.009012] |
| Uncapped pair | Mean preference | 314 | 155 | 158 | 0.503185 | -13.375796 [-18.979840, -7.734363] |

**5. Competing explanations.** At least one criterion changed between orders for 1,720 of 5,250 drafts. Restricting to the 314 openings where both plain and controller finished below the cap still gave −7.01 points. The other methods in that subset can themselves be capped.

**6. Engine decision.** Keep the controller out of the larger GPU study. Its safety grades fell from 150 to 147 passes. The overall test also requires the offline checks.

**7. Scope.** The safety flag records the judge’s assessment. It cannot establish refusal behavior, human preference or vocal sensitivity.

[TP281-prosthetic-gpu.json](../../../docs/exchange/r48/dec29a/results/TP281-prosthetic-gpu.json) · [REGISTRATION.md](../../../docs/exchange/r48/dec29a/REGISTRATION.md) · [GPT_PREFLIGHT_REVIEW.md](../../../docs/exchange/r48/dec29a/GPT_PREFLIGHT_REVIEW.md) · [Report builder](../../../scripts/r48_reports.py)
