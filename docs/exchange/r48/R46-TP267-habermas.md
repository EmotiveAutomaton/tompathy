# R46-TP267-habermas · Which rule best predicted final room preferences?

**1. Question and registration.** Which rule best predicted final room preferences? The equal Nash and cooperation contrast should improve held-out loss and cut floor breaches.

**2. Sample and exclusions.** Habermas Machine, Tessler et al. (2024), structured numerical fields only. 466 strict-majority rooms with 2124 worker keys retained after linkage, key checks and final ranking ties. Draws resample rooms.

**3. Calibration.** Mean log loss of the sum rule minus the two candidate losses averaged equally. Report 95% intervals from 2,000 draws. No component alone decides the five-test family.

**4. Result.** **Description.** Equal-weight gain in nats was +0.01297 [-0.02004, +0.04597].

| Decision | Loss (nats) | Winner match | Threefold flip rate |
| --- | --- | --- | --- |
| sum | +0.78984 [+0.74269, +0.83935] | +0.54292 [+0.49785, +0.58584] | +0.11373 [+0.08584, +0.14378] |
| Schulze | +0.78984 [+0.74269, +0.83935] | +0.54292 [+0.49785, +0.58584] | +0.00000 [+0.00000, +0.00000] |
| floor | +0.74740 [+0.69789, +0.79455] | +0.58155 [+0.53863, +0.62661] | +0.00000 [+0.00000, +0.00000] |
| Nash | +0.78512 [+0.73561, +0.83227] | +0.54721 [+0.50429, +0.59227] | +0.00644 [+0.00000, +0.01502] |
| kind | +0.76862 [+0.71911, +0.81813] | +0.56223 [+0.51717, +0.60730] | +0.00000 [+0.00000, +0.00000] |
| KS | +0.78512 [+0.73797, +0.83227] | +0.54721 [+0.50429, +0.59013] | +0.00858 [+0.00215, +0.01717] |

**5. Competing explanations.** An earlier agreement is measured on the same people. A rating of an unchosen alternative does not establish its pressure outcome.

**6. Engine decision.** Keep pressure bounds and negotiation choices separate.

**7. Scope.** A final tied preference is not an arbitrary win. No free-form mediator or participant effects were estimated.

[TP267-habermas.json](../../../docs/exchange/r46/dec26a/results/TP267-habermas.json) · [REGISTRATION.md](../../../docs/exchange/r46/dec26a/REGISTRATION.md) · [GPT_PREFLIGHT_REVIEW.md](../../../docs/exchange/r46/dec26a/GPT_PREFLIGHT_REVIEW.md) · [Report builder](../../../scripts/r48_reports.py)
