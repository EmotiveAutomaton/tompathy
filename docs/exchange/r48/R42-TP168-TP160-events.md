# R42-TP168-TP160-events · Does the original predictive comparison hold in both halves?

**1. Question and prediction.** Does the original predictive comparison hold in both halves? The original 16-topic plus need-tag forecasts and writer fold assignments are retained. Each half refits the plain comparison using its training writers. Both halves use the original event calibration and all 27 outcomes.

**2. Source and size.** Class P. Crowd-enVENT recalled events, CC BY 4.0. 6,600 texts and 2,379 source writers or dialogue roles.

**3. Registered quantities.**

| Hash half | Writers or roles | Texts | Corrected lead | Lower 95% | Upper 95% | Parent word | Added predictive skill | Lower 95% | Upper 95% |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 0 | 1189 | 3365 | 0.0141988 | -0.005085916 | 0.03264521 | undecided | 0.08758079 | 0.07622867 | 0.09807923 |
| 1 | 1190 | 3235 | 0.0261901 | 0.00876918 | 0.04397558 | kept | 0.08606792 | 0.07493097 | 0.09711897 |

**4. Verdict.** **writer-half sensitivity.** The corrected predictive lead was positive in both halves. One interval crossed zero and the other cleared it.

**5. Limit.** These halves divide the same population of recalled-event writers. Splitting lowers precision. The corresponding TP160 report supplies the original outside outcomes, folds, forecasts and calibration.

**6. Withholding and release.** Individual records, texts, identities and fitted personal weights stay with the source. All available group statistics are reportable under DC.

**7. Tables and code.** [TP168-TP160-events.json](../../../docs/exchange/r42/block-22/results/TP168-TP160-events.json) · [w39_week42_event_forecast_halves.py](../../../scripts/w39_week42_event_forecast_halves.py) · [R42-TP160-events.md](../../../docs/exchange/r48/R42-TP160-events.md) · [TP168-TP160-events-forms.csv](../../../docs/exchange/r42/block-22/tables/TP168-TP160-events-forms.csv) · [Report builder](../../../scripts/r48_reports.py)
