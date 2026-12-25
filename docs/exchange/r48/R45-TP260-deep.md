# R45-TP260-deep · How often does the display pass two controls on random signals?

**1. Question and registration.** How often does the display pass two controls on random signals? Require the joint threshold and report each marginal rate.

**2. Sample and exclusions.** TP260-cal. Fixed display operator and synthetic null panels. 1,000 independent panels of 32 simulated sessions each, including 800 fresh panels. No human contributor cells.

**3. Calibration.** Intervals use 2,000 draws with replacement of the 1,000 binary panel decisions, conditional on the generator. Check pooled counts against both receipts. Operator pin matched. The parent fixture saw zero prefix changes in 100 replays. No human recovery test.

**4. Result.** **Calibration.** The joint screen called 16 of 1,000 nulls positive. Rotation alone called 56 and signed permutation 54.

| Control | New false /800 | Pooled false /1,000 | Rate 95% |
| --- | --- | --- | --- |
| Joint | 14 | 16 | [0.009, 0.024] |
| Stranger | 27 | 34 | [0.023, 0.046] |
| Rotation | 44 | 56 | [0.043, 0.071] |
| Signed permutation | 44 | 54 | [0.041, 0.068] |

**5. Competing explanations.** Pair the same null streams with unrelated sessions and rotate or permute the coordinates. Count each individual comparison separately.

**6. Engine decision.** The joint rate clears the 50/1,000 ceiling. Neither marginal rotation rate clears it. Retain the speaker gate.

**7. Scope.** Random-signal controls cannot demonstrate alignment with the right human speaker.

[TP260-deep.json](../../../docs/exchange/r45/dec23a/results/TP260-deep.json) · [REGISTRATION.md](../../../docs/exchange/r45/dec23a/REGISTRATION.md) · [GPT_PREFLIGHT_REVIEW.md](../../../docs/exchange/r45/dec23a/GPT_PREFLIGHT_REVIEW.md) · [Report builder](../../../scripts/r48_reports.py)
