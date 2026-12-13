# R42-TP172-coso-eight-fields · Does the predictive comparison change with different appraisal fields?

**1. Question and prediction.** Does the predictive comparison change with different appraisal fields? Keep log word count and substitute the indicated appraisal fields for signed pleasantness. Use each field's correlation across paired reader means for the same sampled writers or dialogue roles. Reuse the original five-fold forecasts, writer resamples and shuffles.

**2. Source and size.** Class P. CoSoWELL Release 2 personal narratives and matched surveys. 8,832 eligible texts from 1,506 writers.

**3. Registered quantities.**

| Forecast | Corrected lead | Lower 95% | Upper 95% | Added skill | Lower 95% | Upper 95% | Lead shuffle passes | Added shuffle passes |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| both-k16-adjusted | -0.9075317 | -0.9373215 | -0.8720636 | 0.02354331 | 0.008123598 | 0.03920911 | 0 | 0 |
| both-k32-adjusted | -0.9152749 | -0.946136 | -0.8785919 | 0.02400348 | 0.008368576 | 0.03991437 | 0 | 0 |
| both-k8-adjusted | -0.8912328 | -0.9292722 | -0.8550235 | 0.01446828 | -0.001530323 | 0.0295584 | 0 | 1 |

**4. Verdict.** **sensitivity.** The primary corrected lead was -0.91527 (-0.94614 to -0.87859). Added skill was 0.02400 (0.00837 to 0.03991).

**5. Limit.** Both readers can share measurement error. A predictive lead does not identify what in the text produced it. The registered primary test used length and signed pleasantness. The alternatives use the same source and folds.

**6. Withholding and release.** Individual records, texts, identities and fitted personal weights stay with the source. All available group statistics are reportable under DC.

**7. Tables and code.** [TP172-coso-eight-fields.json](../../../docs/exchange/r42/block-32/results/TP172-coso-eight-fields.json) · [w39_week42_negotiation_grid.py](../../../scripts/w39_week42_negotiation_grid.py) · [R42-TP160-coso.md](../../../docs/exchange/r48/R42-TP160-coso.md) · [TP172-coso-eight-fields-agreement.csv](../../../docs/exchange/r42/block-32/tables/TP172-coso-eight-fields-agreement.csv) · [Report builder](../../../scripts/r48_reports.py)
