# R42-TP172-negotiation-eight-fields · How sensitive is the negotiation forecast to the fields included in the plain comparison?

**1. Question and prediction.** How sensitive is the negotiation forecast to the fields included in the plain comparison? Keep log word count and substitute the indicated appraisal fields for signed pleasantness. Use each field's correlation across paired reader means for the same sampled dialogue roles. Reuse the original five-fold forecasts, writer resamples and shuffles.

**2. Source and size.** Class P. CaSiNo negotiations, ordinary turns only. 11,919 ordinary turns in 1,030 dialogues, 2,060 dialogue roles. A prespecified sample of 300 roles supplies field-specific agreements.

**3. Registered quantities.**

| Forecast | Ordinary lead | Lower 95% | Upper 95% | Corrected lead | Lower 95% | Upper 95% | Added skill | Lower 95% | Upper 95% | Ordinary lead shuffle passes | Added shuffle passes |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| both-32 | -0.08358237 | -0.1261688 | -0.04020076 | unavailable | — | — | 0.01240164 | 0.003352587 | 0.02158564 | 0 | 1 |
| extra-32 | -0.1009694 | -0.1438168 | -0.05877743 | unavailable | — | — | 0.007225362 | -0.0002574499 | 0.01508838 | 0 | 2 |
| topics-32 | -0.08384579 | -0.1287084 | -0.04061225 | unavailable | — | — | 0.01452259 | 0.005183664 | 0.024255 | 0 | 0 |

**4. Verdict.** **descriptive sensitivity.** Primary ordinary lead -0.08358 [-0.12617, -0.04020]. Added skill 0.01240 [0.00335, 0.02159]. Corrected lead unavailable.

**5. Limit.** These are sensitivity estimates. Two roles can belong to the same dialogue, and global participant identity is unavailable. A missing correction factor caused the operator to assign a perfect score to the comparison. The affected corrected estimates, intervals and shuffle counts in the original receipt are unusable. Ordinary lead and added skill are unaffected. TP160-negotiation supplies the original folds, forecast and two-column comparator.

**6. Withholding and release.** Individual records, texts, identities and fitted personal weights stay with the source. All available group statistics are reportable under DC.

**7. Tables and code.** [TP172-negotiation-eight-fields.json](../../../docs/exchange/r42/block-28/results/TP172-negotiation-eight-fields.json) · [w39_week42_negotiation_grid.py](../../../scripts/w39_week42_negotiation_grid.py) · [R42-TP160-negotiation.md](../../../docs/exchange/r48/R42-TP160-negotiation.md) · [TP172-negotiation-eight-fields-field-agreements.csv](../../../docs/exchange/r42/block-28/tables/TP172-negotiation-eight-fields-field-agreements.csv) · [Report builder](../../../scripts/r48_reports.py)
