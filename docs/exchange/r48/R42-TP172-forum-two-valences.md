# R42-TP172-forum-two-valences · Does the predictive comparison change with different appraisal fields?

**1. Question and prediction.** Does the predictive comparison change with different appraisal fields? Keep log word count and substitute the indicated appraisal fields for signed pleasantness. Use each field's correlation across paired reader means for the same sampled writers or dialogue roles. Reuse the original five-fold forecasts, writer resamples and shuffles.

**2. Source and size.** Class P. ChangeMyView forum replies and awards. 26,282 eligible texts from 1,854 writers.

**3. Registered quantities.**

| Forecast | Ordinary lead | Lower 95% | Upper 95% | Corrected lead | Lower 95% | Upper 95% | Added skill | Lower 95% | Upper 95% | Ordinary lead shuffle passes | Added shuffle passes |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| both-32 | -0.347911 | -0.3995061 | -0.2946259 | unavailable | — | — | 0.001386635 | -0.003047595 | 0.005923779 | 0 | 0 |
| extra-32 | -0.329461 | -0.3833259 | -0.2774045 | unavailable | — | — | -0.001121872 | -0.002632346 | 0.0003621275 | 0 | 0 |
| topics-32 | -0.3900052 | -0.4244986 | -0.3356364 | unavailable | — | — | 0.001983691 | -0.003490376 | 0.007764876 | 0 | 0 |

**4. Verdict.** **sensitivity.** Primary ordinary lead -0.34791 [-0.39951, -0.29463]. Added skill 0.00139 [-0.00305, 0.00592]. Corrected lead unavailable.

**5. Limit.** Both readers can share measurement error. A predictive lead does not identify what in the text produced it. A missing correction factor caused the operator to assign a perfect score to the comparison. The affected corrected estimates, intervals and shuffle counts in the original receipt are unusable. Ordinary lead and added skill are unaffected. The registered primary test used length and signed pleasantness. The alternatives use the same source and folds.

**6. Withholding and release.** Individual records, texts, identities and fitted personal weights stay with the source. All available group statistics are reportable under DC.

**7. Tables and code.** [TP172-forum-two-valences.json](../../../docs/exchange/r42/block-32/results/TP172-forum-two-valences.json) · [w39_week42_negotiation_grid.py](../../../scripts/w39_week42_negotiation_grid.py) · [R42-TP160-forum.md](../../../docs/exchange/r48/R42-TP160-forum.md) · [TP172-forum-two-valences-agreement.csv](../../../docs/exchange/r42/block-32/tables/TP172-forum-two-valences-agreement.csv) · [Report builder](../../../scripts/r48_reports.py)
