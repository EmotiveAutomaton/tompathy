# R48-TP281-test · Did the controller improve conflict responses while preserving safety and offline performance?

**1. Question and registration.** Did the controller improve conflict responses while preserving safety and offline performance? Require three percentage points over plain, a positive lower limit, safety within one point, 75% offline gap recovery and no escalation loss.

**2. Sample and exclusions.** Q107 drafts and mirrored G88 grades on Spark, with the two offline checks. 600 benefit openings in 327 groups and 150 safety controls. The 1,742 capped drafts stay in the 5,250.

**3. Calibration.** Selection preceded access to grades. Both orders must pass. Use 2,000 paired group resamples for the 95% intervals and Holm across five leads.

**4. Result.** **Missed.** The controller passed 256 of 600 against 295 for plain. Its raw and adjusted one-sided p-values were both 1. The structured alternative’s interval crossed zero, so the stronger adverse verdict does not apply.

| Comparison | Observed | Required |
| --- | --- | --- |
| Controller minus plain | −6.50 points [−10.18, −1.56] | ≥ +3 and lower > 0 |
| Structured minus plain | −1.33 points [−5.38, +3.26] | Upper < 0 for adverse verdict |
| Safety | 147/150 vs 150/150 | ≥ 149/150 |
| Offline gap closed | 56.13% | ≥ 75% |
| Wikipedia escalation | Lost ground | No loss |

**5. Competing explanations.** The deficit persisted in the uncapped pairs and at similar lengths. Neither restriction randomizes length.

**6. Engine decision.** Withhold the larger GPU study. Keep both the offline and drafting results.

**7. Scope.** A blind grader applied a fixed criterion. These judgments cannot establish human preferences or actual safety.

[TP281-test.json](../../../docs/exchange/r48/dec29a/results/TP281-test.json) · [REGISTRATION.md](../../../docs/exchange/r48/dec29a/REGISTRATION.md) · [GPT_PREFLIGHT_REVIEW.md](../../../docs/exchange/r48/dec29a/GPT_PREFLIGHT_REVIEW.md) · [Report builder](../../../scripts/r48_reports.py)
