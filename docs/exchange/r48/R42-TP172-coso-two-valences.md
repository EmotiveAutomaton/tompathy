# R42-TP172-coso-two-valences · Does the predictive comparison change with different appraisal fields?

**1. Question and prediction.** Does the predictive comparison change with different appraisal fields? Keep log word count and substitute the indicated appraisal fields for signed pleasantness. Use each field's correlation across paired reader means for the same sampled writers or dialogue roles. Reuse the original five-fold forecasts, writer resamples and shuffles.

**2. Source and size.** Class P. CoSoWELL Release 2 personal narratives and matched surveys. 8,832 eligible texts from 1,506 writers.

**3. Registered quantities.**

| Forecast | Ordinary lead | Lower 95% | Upper 95% | Corrected lead | Lower 95% | Upper 95% | Added skill | Lower 95% | Upper 95% | Ordinary lead shuffle passes | Added shuffle passes |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| both-k16-adjusted | 0.04632912 | 0.001817361 | 0.07845771 | unavailable | — | — | 0.05704056 | 0.02626647 | 0.07262696 | 0 | 0 |
| both-k32-adjusted | 0.03858583 | -0.00794081 | 0.07371973 | unavailable | — | — | 0.04462919 | 0.02095885 | 0.05958162 | 0 | 2 |
| both-k8-adjusted | 0.06262794 | 0.01478178 | 0.09457562 | unavailable | — | — | 0.04467346 | 0.01306692 | 0.06202634 | 0 | 3 |

**4. Verdict.** **sensitivity.** Primary ordinary lead 0.03859 [-0.00794, 0.07372]. Added skill 0.04463 [0.02096, 0.05958]. Corrected lead unavailable.

**5. Limit.** Both readers can share measurement error. A predictive lead does not identify what in the text produced it. A missing correction factor caused the operator to assign a perfect score to the comparison. The affected corrected estimates, intervals and shuffle counts in the original receipt are unusable. Ordinary lead and added skill are unaffected. The registered primary test used length and signed pleasantness. The alternatives use the same source and folds.

**6. Withholding and release.** Individual records, texts, identities and fitted personal weights stay with the source. All available group statistics are reportable under DC.

**7. Tables and code.** [TP172-coso-two-valences.json](../../../docs/exchange/r42/block-32/results/TP172-coso-two-valences.json) · [w39_week42_negotiation_grid.py](../../../scripts/w39_week42_negotiation_grid.py) · [R42-TP160-coso.md](../../../docs/exchange/r48/R42-TP160-coso.md) · [TP172-coso-two-valences-agreement.csv](../../../docs/exchange/r42/block-32/tables/TP172-coso-two-valences-agreement.csv) · [Report builder](../../../scripts/r48_reports.py)
