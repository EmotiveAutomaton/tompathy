# R42-TP160-negotiation · Do topic and need readings predict partner liking and satisfaction beyond length and pleasantness?

**1. Question and prediction.** Do topic and need readings predict partner liking and satisfaction beyond length and pleasantness? Retain the original negotiation roles, forecasts and folds. Apply the supplied corrected-lead rule and all registered controls.

**2. Source and size.** Class P. Released CaSiNo ordinary negotiation turns and partner ratings. 11,919 ordinary turns, 2,060 dialogue roles, two partner ratings. The primary panel has both readings and 32 topics.

**3. Registered quantities.**

| Quantity | Mean | Lower 95% | Upper 95% | Passes / 200 |
| --- | --- | --- | --- | --- |
| lead | -0.08949523 | -0.1336243 | -0.04558663 | 0 |
| lead_corrected | -0.1231662 | -0.1705233 | -0.07551155 | 0 |
| adds | 0.01641567 | 0.005327083 | 0.02724296 | 1 |

**4. Verdict.** **gone.** The word is gone by trails: length and pleasantness predicted better. The corrected mean lead was -0.12317 (95% interval -0.17052 to -0.07551); the ordinary lead was -0.08950 (95% interval -0.13362 to -0.04559). Adding the readings to plain features still gained 0.01642 (95% interval 0.00533 to 0.02724), with 1/200 shuffled controls passing. The length-only replay passed at the .077473 margin. The corrected margin was .095188, and every null condition had 0/20 false keeps. The nonlinear comparison also favored plain features.

**5. Limit.** Intervals use 2,000 whole-role resamples of fixed forecasts. A person can appear in more than one dialogue; global participant identity is unavailable. This is one of five primary sources, of which two remain pending. The original topic-and-tag result and length replay appear beside every panel and score.

**6. Withholding and release.** Individual records, texts, identities and fitted personal weights stay with the source. All available group statistics are reportable under DC.

**7. Tables and code.** [TP160-negotiation.json](../../../docs/exchange/r42/block-09/results/TP160-negotiation.json) · [w39_week42_lead.py](../../../scripts/w39_week42_lead.py) · [w39_week42_forecasts.py](../../../scripts/w39_week42_forecasts.py) · [R42-TP160-cal-negotiation.md](../../../docs/exchange/r48/R42-TP160-cal-negotiation.md) · [TP160-negotiation-panels.csv](../../../docs/exchange/r42/block-09/tables/TP160-negotiation-panels.csv) · [TP160-negotiation-scores.csv](../../../docs/exchange/r42/block-09/tables/TP160-negotiation-scores.csv) · [TP160-negotiation-replay.csv](../../../docs/exchange/r42/block-09/tables/TP160-negotiation-replay.csv) · [Report builder](../../../scripts/r48_reports.py)
