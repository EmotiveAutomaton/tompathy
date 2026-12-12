# R42-TP160-talk-early · Do topics and need tags predict administrator status beyond length and early pleasantness?

**1. Question and prediction.** Do topics and need tags predict administrator status beyond length and early pleasantness? Reuse the original speaker folds and forecasts. Give length its whole-message measure and estimate signed pleasantness using the selected twenty messages per speaker.

**2. Source and size.** Class P. Wikipedia talk-page messages and the public administrator indicator. CC BY-SA 4.0. 190,368 messages from 2,948 speakers. Q80 selected 58,960 messages for pleasantness. At least one usable early reading was available for 2,944 speakers.

**3. Registered quantities.**

| Quantity | Estimate | Lower 95% | Upper 95% | Passes / 200 shuffles |
| --- | --- | --- | --- | --- |
| lead | 0.176921 | 0.1271863 | 0.2141584 | 0 |
| lead_corrected | 0.176883 | 0.1270424 | 0.2141584 | 0 |
| adds | 0.1748667 | 0.1273778 | 0.2109347 | 1 |

**4. Verdict.** **kept (early).** The registered word is kept, provisionally. The corrected predictive lead was 0.17688 (95% interval 0.12704 to 0.21416). Adding topics and tags to the plain features gave 0.17487 (95% interval 0.12738 to 0.21093). The length-only replay reproduced the earlier gain of .16798. The nonlinear plain-feature comparison gave an ordinary lead of 0.17604 (95% interval 0.12842 to 0.21339).

**5. Limit.** The outcome is an administrator flag. Intervals resample speakers 2,000 times with fixed forecasts. The full Q81 pass will replace this early result in the five-source table. Shared reader error could weaken the correction. The packet cites Westfall and Yarkoni (2016) for the effects of measurement error when comparing predictors. The packet did not independently check that paper. The source calibration supplied margins .028370 and .059904 for the ordinary and corrected lead.

**6. Withholding and release.** Individual records, texts, identities and fitted personal weights stay with the source. All available group statistics are reportable under DC.

**7. Tables and code.** [TP160-talk-early.json](../../../docs/exchange/r42/block-16/results/TP160-talk-early.json) · [w39_week42_forecasts.py](../../../scripts/w39_week42_forecasts.py) · [w39_week42_lead.py](../../../scripts/w39_week42_lead.py) · [R42-TP160-cal-talk.md](../../../docs/exchange/r48/R42-TP160-cal-talk.md) · [R41-TP156-TP141-talk.md](../../../docs/exchange/r48/R41-TP156-TP141-talk.md) · [TP160-talk-early-panels.csv](../../../docs/exchange/r42/block-16/tables/TP160-talk-early-panels.csv) · [TP160-talk-early-replay.csv](../../../docs/exchange/r42/block-16/tables/TP160-talk-early-replay.csv) · [Report builder](../../../scripts/r48_reports.py)
