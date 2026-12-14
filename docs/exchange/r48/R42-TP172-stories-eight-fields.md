# R42-TP172-stories-eight-fields · Does the predictive comparison change with different appraisal fields?

**1. Question and prediction.** Does the predictive comparison change with different appraisal fields? Keep log word count and substitute the indicated appraisal fields for signed pleasantness. Use each field's correlation across paired reader means for the same sampled writers or dialogue roles. Reuse the original five-fold forecasts, writer resamples and shuffles.

**2. Source and size.** Class P. Hippocorpus V3 recalled stories. Local test with aggregate reporting. 2,629 eligible texts from 2,589 writers.

**3. Registered quantities.**

| Forecast | Ordinary lead | Lower 95% | Upper 95% | Corrected lead | Lower 95% | Upper 95% | Added skill | Lower 95% | Upper 95% | Ordinary lead shuffle passes | Added shuffle passes |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| both-16 | 0.008509742 | -0.04166271 | 0.05583939 | unavailable | — | — | 0.003068991 | -0.01525346 | 0.02044402 | 0 | 2 |
| both-8 | -0.01068363 | -0.05661955 | 0.03841671 | unavailable | — | — | 0.0007551142 | -0.01002976 | 0.01211087 | 0 | 0 |
| extra-16 | 0.008378742 | -0.04002299 | 0.05608658 | unavailable | — | — | 0.008363825 | -0.01016669 | 0.02773455 | 0 | 0 |
| extra-8 | 0.008378742 | -0.04002299 | 0.05608658 | unavailable | — | — | 0.008363825 | -0.01016669 | 0.02773455 | 0 | 0 |
| topics-16 | -0.008810107 | -0.0556347 | 0.04092914 | unavailable | — | — | -0.0001240914 | -0.009856951 | 0.009976064 | 0 | 0 |
| topics-8 | -0.0130272 | -0.06153444 | 0.03486829 | unavailable | — | — | -0.002889625 | -0.007719615 | 0.001691508 | 0 | 3 |

**4. Verdict.** **sensitivity.** Primary ordinary lead 0.00851 [-0.04166, 0.05584]. Added skill 0.00307 [-0.01525, 0.02044]. Corrected lead unavailable.

**5. Limit.** Both readers can share measurement error. A predictive lead does not identify what in the text produced it. A missing correction factor caused the operator to assign a perfect score to the comparison. The affected corrected estimates, intervals and shuffle counts in the original receipt are unusable. Ordinary lead and added skill are unaffected. The registered primary test used length and signed pleasantness. The alternatives use the same source and folds.

**6. Withholding and release.** Individual records, texts, identities and fitted personal weights stay with the source. All available group statistics are reportable under DC.

**7. Tables and code.** [TP172-stories-eight-fields.json](../../../docs/exchange/r42/block-32/results/TP172-stories-eight-fields.json) · [w39_week42_negotiation_grid.py](../../../scripts/w39_week42_negotiation_grid.py) · [R42-TP160-stories.md](../../../docs/exchange/r48/R42-TP160-stories.md) · [TP172-stories-eight-fields-agreement.csv](../../../docs/exchange/r42/block-32/tables/TP172-stories-eight-fields-agreement.csv) · [Report builder](../../../scripts/r48_reports.py)
