# R42-TP172-stories-two-valences · Does the predictive comparison change with different appraisal fields?

**1. Question and prediction.** Does the predictive comparison change with different appraisal fields? Keep log word count and substitute the indicated appraisal fields for signed pleasantness. Use each field's correlation across paired reader means for the same sampled writers or dialogue roles. Reuse the original five-fold forecasts, writer resamples and shuffles.

**2. Source and size.** Class P. Hippocorpus V3 recalled stories. Local test with aggregate reporting. 2,629 eligible texts from 2,589 writers.

**3. Registered quantities.**

| Forecast | Corrected lead | Lower 95% | Upper 95% | Added skill | Lower 95% | Upper 95% | Lead shuffle passes | Added shuffle passes |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| both-16 | 0.02419657 | -0.05930406 | 0.07285773 | 0.01911443 | -0.01302473 | 0.0479202 | 0 | 2 |
| both-8 | 0.005003201 | -0.07388612 | 0.05217909 | 0.01038881 | -0.0135278 | 0.03350427 | 0 | 0 |
| extra-16 | 0.02406557 | -0.0577278 | 0.0720593 | 0.02491056 | -0.008744397 | 0.05547059 | 0 | 0 |
| extra-8 | 0.02406557 | -0.0577278 | 0.0720593 | 0.02491056 | -0.008744397 | 0.05547059 | 0 | 0 |
| topics-16 | 0.006876725 | -0.07370734 | 0.05640014 | 0.004446292 | -0.01617332 | 0.0249205 | 0 | 0 |
| topics-8 | 0.002659634 | -0.0736487 | 0.05206998 | -0.005805559 | -0.01777896 | 0.006512681 | 0 | 0 |

**4. Verdict.** **sensitivity.** The primary corrected lead was 0.02420 (-0.05930 to 0.07286). Added skill was 0.01911 (-0.01302 to 0.04792).

**5. Limit.** Both readers can share measurement error. A predictive lead does not identify what in the text produced it. The registered primary test used length and signed pleasantness. The alternatives use the same source and folds.

**6. Withholding and release.** Individual records, texts, identities and fitted personal weights stay with the source. All available group statistics are reportable under DC.

**7. Tables and code.** [TP172-stories-two-valences.json](../../../docs/exchange/r42/block-32/results/TP172-stories-two-valences.json) · [w39_week42_negotiation_grid.py](../../../scripts/w39_week42_negotiation_grid.py) · [R42-TP160-stories.md](../../../docs/exchange/r48/R42-TP160-stories.md) · [TP172-stories-two-valences-agreement.csv](../../../docs/exchange/r42/block-32/tables/TP172-stories-two-valences-agreement.csv) · [Report builder](../../../scripts/r48_reports.py)
