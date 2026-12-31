# R49-TP287-cal · Does coordinate shrinkage recover the speech signal in fresh controls?

**1. Question and registration.** Does coordinate shrinkage recover the speech signal in fresh controls? Require 190 planted recoveries and no more than 14 positive calls on 400 nulls.

**2. Sample and exclusions.** Synthetic speaker panels with grouped held-out speech features. 200 new panels with two null comparisons each.

**3. Calibration.** Fit training-only scaling and elastic LASSO without isotropic whitening.

**4. Result.** **Passed.** 198 of 200 recoveries. Neither null produced a false call.

| Check | Calls | Total |
| --- | --- | --- |
| Planted | 198 | 200 |
| Pitch | 0 | 200 |
| Smooth or continuum | 0 | 200 |

**5. Competing explanations.** A sparse planted addition is easier to recover than a diffuse vocal pattern.

**6. Engine decision.** Continue the independent geometry and swap checks.

**7. Scope.** This test supplies no conversational evidence.

[TP287-cal.json](../../../docs/exchange/r49/dec30a/results/TP287-cal.json) · [REGISTRATION.md](../../../docs/exchange/r49/dec30a/REGISTRATION.md) · [GPT_PREFLIGHT_REVIEW.md](../../../docs/exchange/r49/dec30a/GPT_PREFLIGHT_REVIEW.md) · [Report builder](../../../scripts/r48_reports.py)
