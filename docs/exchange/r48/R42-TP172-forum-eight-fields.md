# R42-TP172-forum-eight-fields · Does the predictive comparison change with different appraisal fields?

**1. Question and prediction.** Does the predictive comparison change with different appraisal fields? Keep log word count and substitute the indicated appraisal fields for signed pleasantness. Use each field's correlation across paired reader means for the same sampled writers or dialogue roles. Reuse the original five-fold forecasts, writer resamples and shuffles.

**2. Source and size.** Class P. ChangeMyView forum replies and awards. 26,282 eligible texts from 1,854 writers.

**3. Registered quantities.**

| Forecast | Ordinary lead | Lower 95% | Upper 95% | Corrected lead | Lower 95% | Upper 95% | Added skill | Lower 95% | Upper 95% | Ordinary lead shuffle passes | Added shuffle passes |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| both-32 | -0.3535302 | -0.4061799 | -0.3004826 | unavailable | — | — | 0.001158776 | -0.003157792 | 0.005758515 | 0 | 0 |
| extra-32 | -0.3350801 | -0.3877251 | -0.282277 | unavailable | — | — | -0.0006368253 | -0.002047364 | 0.0008405839 | 0 | 0 |
| topics-32 | -0.3956244 | -0.431413 | -0.3408625 | unavailable | — | — | 0.001920202 | -0.003831573 | 0.00801104 | 0 | 0 |

**4. Verdict.** **sensitivity.** Primary ordinary lead -0.35353 [-0.40618, -0.30048]. Added skill 0.00116 [-0.00316, 0.00576]. Corrected lead unavailable.

**5. Limit.** Both readers can share measurement error. A predictive lead does not identify what in the text produced it. A missing correction factor caused the operator to assign a perfect score to the comparison. The affected corrected estimates, intervals and shuffle counts in the original receipt are unusable. Ordinary lead and added skill are unaffected. The registered primary test used length and signed pleasantness. The alternatives use the same source and folds.

**6. Withholding and release.** Individual records, texts, identities and fitted personal weights stay with the source. All available group statistics are reportable under DC.

**7. Tables and code.** [TP172-forum-eight-fields.json](../../../docs/exchange/r42/block-32/results/TP172-forum-eight-fields.json) · [w39_week42_negotiation_grid.py](../../../scripts/w39_week42_negotiation_grid.py) · [R42-TP160-forum.md](../../../docs/exchange/r48/R42-TP160-forum.md) · [TP172-forum-eight-fields-agreement.csv](../../../docs/exchange/r42/block-32/tables/TP172-forum-eight-fields-agreement.csv) · [Report builder](../../../scripts/r48_reports.py)
