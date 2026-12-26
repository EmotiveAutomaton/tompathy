# R46-TP267-multipref · Does normalization improve a withheld preference prediction?

**1. Question and registration.** Does normalization improve a withheld preference prediction? The equal Nash and cooperation contrast should improve held-out loss and cut floor breaches.

**2. Sample and exclusions.** MultiPref, structured five-level preferences. 7701 decisive held judgments from 226 held evaluators in 4879 prompt groups. Resample groups and judges.

**3. Calibration.** Mean log loss of the sum rule minus the two candidate losses averaged equally. Report 95% intervals from 2,000 draws. No component alone decides the five-test family.

**4. Result.** **Description.** Paired gain in nats was -0.03281 [-0.04697, -0.01923].

| Decision | Loss (nats) | Winner match | Threefold flip rate |
| --- | --- | --- | --- |
| sum | +0.64946 [+0.62689, +0.67170] | +0.67069 [+0.65045, +0.69124] | +0.10739 [+0.09578, +0.11961] |
| Schulze | +0.64946 [+0.62801, +0.67150] | +0.67069 [+0.65063, +0.69022] | +0.04454 [+0.03644, +0.05305] |
| floor | +0.68456 [+0.66373, +0.70504] | +0.63875 [+0.62010, +0.65771] | +0.00000 [+0.00000, +0.00000] |
| Nash | +0.68228 [+0.66157, +0.70300] | +0.64083 [+0.62196, +0.65967] | +0.00480 [+0.00241, +0.00790] |
| kind | +0.68228 [+0.66157, +0.70300] | +0.64083 [+0.62196, +0.65967] | +0.00000 [+0.00000, +0.00000] |
| KS | +0.68228 [+0.66157, +0.70300] | +0.64083 [+0.62196, +0.65967] | +0.00480 [+0.00241, +0.00790] |

**5. Competing explanations.** Repeated judges contribute history from different prompt folds. Excluding withheld ties restricts interpretation to decisive judgments.

**6. Engine decision.** Keep this as a menu comparison.

**7. Scope.** Checked reasons cannot establish a personal floor or estimate welfare outside an offered pair.

[TP267-multipref.json](../../../docs/exchange/r46/dec26a/results/TP267-multipref.json) · [REGISTRATION.md](../../../docs/exchange/r46/dec26a/REGISTRATION.md) · [GPT_PREFLIGHT_REVIEW.md](../../../docs/exchange/r46/dec26a/GPT_PREFLIGHT_REVIEW.md) · [Report builder](../../../scripts/r48_reports.py)
