# R42-TP172-negotiation-two-valences · How sensitive is the negotiation forecast to the fields included in the plain comparison?

**1. Question and prediction.** How sensitive is the negotiation forecast to the fields included in the plain comparison? Keep log word count and substitute the indicated appraisal fields for signed pleasantness. Use each field's correlation across paired reader means for the same sampled dialogue roles. Reuse the original five-fold forecasts, writer resamples and shuffles.

**2. Source and size.** Class P. CaSiNo negotiations, ordinary turns only. 11,919 ordinary turns in 1,030 dialogues, 2,060 dialogue roles. A prespecified sample of 300 roles supplies field-specific agreements.

**3. Registered quantities.**

| Forecast | Ordinary lead | Lower 95% | Upper 95% | Corrected lead | Lower 95% | Upper 95% | Added skill | Lower 95% | Upper 95% | Ordinary lead shuffle passes | Added shuffle passes |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| both-32 | -0.08614681 | -0.1300139 | -0.0412726 | unavailable | — | — | 0.01623913 | 0.005352387 | 0.02698918 | 0 | 1 |
| extra-32 | -0.1035338 | -0.1461408 | -0.05909272 | unavailable | — | — | 0.00979526 | 0.0004860902 | 0.01927181 | 0 | 1 |
| topics-32 | -0.08641022 | -0.1310598 | -0.04167377 | unavailable | — | — | 0.01761507 | 0.006564345 | 0.02900632 | 0 | 0 |

**4. Verdict.** **descriptive sensitivity.** Primary ordinary lead -0.08615 [-0.13001, -0.04127]. Added skill 0.01624 [0.00535, 0.02699]. Corrected lead unavailable.

**5. Limit.** These are sensitivity estimates. Two roles can belong to the same dialogue, and global participant identity is unavailable. A missing correction factor caused the operator to assign a perfect score to the comparison. The affected corrected estimates, intervals and shuffle counts in the original receipt are unusable. Ordinary lead and added skill are unaffected. TP160-negotiation supplies the original folds, forecast and two-column comparator.

**6. Withholding and release.** Individual records, texts, identities and fitted personal weights stay with the source. All available group statistics are reportable under DC.

**7. Tables and code.** [TP172-negotiation-two-valences.json](../../../docs/exchange/r42/block-28/results/TP172-negotiation-two-valences.json) · [w39_week42_negotiation_grid.py](../../../scripts/w39_week42_negotiation_grid.py) · [R42-TP160-negotiation.md](../../../docs/exchange/r48/R42-TP160-negotiation.md) · [TP172-negotiation-two-valences-field-agreements.csv](../../../docs/exchange/r42/block-28/tables/TP172-negotiation-two-valences-field-agreements.csv) · [Report builder](../../../scripts/r48_reports.py)
