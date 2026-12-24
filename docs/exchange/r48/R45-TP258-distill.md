# R45-TP258-distill · Can independent writers supply eight nonconstant appraisal predictions for the reply panel?

**1. Question and registration.** Can independent writers supply eight nonconstant appraisal predictions for the reply panel? Distilled outputs should approximate the teacher on unseen writers.

**2. Sample and exclusions.** Winning Arguments. Frozen Q64 MiniLM vectors and previously saved G52 reader ratings. 26,282 prior replies screened. Exclude every target thread and writer. Train on 1,996 rows from 442 writers. Evaluate agreement on 496 rows from 108 disjoint writers. No award field entered.

**3. Calibration.** Complete codes only. 2,000 whole-writer draws. Direct ridge and SVD coefficients differed by at most 1.96e-14. All eight columns vary. No human calibration or causal claim.

**4. Result.** **Description.** All eight point estimates improved over a training mean. The largest decrease in mean absolute error was .302 rating points for responsibility assigned to another.

| Reader field | Reduction in absolute error | 95% low | 95% high |
| --- | --- | --- | --- |
| pleasantness | 0.1539266 | 0.09723353 | 0.2074783 |
| unpleasantness | 0.2013972 | 0.1442686 | 0.2527809 |
| self_responsblt | 0.1457579 | 0.09998095 | 0.1905538 |
| goal_support | 0.0544326 | 0.004237252 | 0.1055064 |
| social_norms | 0.02416466 | -0.01487351 | 0.06338618 |
| other_responsblt | 0.3019511 | 0.24093 | 0.3614103 |
| standards | 0.04364746 | -0.002354713 | 0.08920494 |
| suddenness | 0.07031136 | 0.02407152 | 0.1112377 |

**5. Competing explanations.** The reader is a model. Matching its outputs does not validate a human judgment.

**6. Engine decision.** Use all eight columns, without selecting by agreement, in the separate award description.

**7. Scope.** Training and validation concern frequent respondents. This is a check on approximation of one reader.

[TP258-distill.json](../../../docs/exchange/r45/dec23a/results/TP258-distill.json) · [REGISTRATION.md](../../../docs/exchange/r45/dec23a/REGISTRATION.md) · [GPT_PREFLIGHT_REVIEW.md](../../../docs/exchange/r45/dec23a/GPT_PREFLIGHT_REVIEW.md) · [Report builder](../../../scripts/r48_reports.py)
