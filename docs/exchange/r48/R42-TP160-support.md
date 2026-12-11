# R42-TP160-support · Do these readings predict outside ratings beyond length and pleasantness?

**1. Question and prediction.** Do these readings predict outside ratings beyond length and pleasantness? Use original held-out forecasts, the supplied corrected lead and its source calibration. Keep the original folds and report all controls.

**2. Source and size.** Class P. Foundational Need-Support Studies 1–2, released pooled narratives. 1,104 writers, each with one episode and ratings of competence and relatedness balance.

**3. Registered quantities.**

| Quantity | Estimate | Lower 95% | Upper 95% | Passes / 200 shuffles |
| --- | --- | --- | --- | --- |
| lead | -0.2091498 | -0.2625786 | -0.1555923 | 0 |
| lead_corrected | -0.2230677 | -0.2769394 | -0.1690091 | 0 |
| adds | -0.001911954 | -0.01892434 | 0.01424117 | 0 |

**4. Verdict.** **gone.** The registered word was gone. The mean lead was -0.20915 (95% interval -0.26258 to -0.15559), and its corrected value was -0.22307 (95% interval -0.27694 to -0.16901). The lead and corrected-lead controls passed on 0/200 and 0/200 shuffles. The source margins were 0.063241 and 0.057616. Length and pleasantness predicted the two self-ratings better. Adding the reading to them had an interval spanning zero. The nonlinear comparison also favored the plain features.

**5. Limit.** The comparison uses 2,000 whole-writer resamples of fixed forecasts. Both readers may share measurement error. This historical source is outside the five-source handoff claim. The original Round 41 topic-and-tag comparison and its length replay are printed for every outcome.

**6. Withholding and release.** Individual records, texts, identities and fitted personal weights stay with the source. All available group statistics are reportable under DC.

**7. Tables and code.** [TP160-support.json](../../../docs/exchange/r42/block-08/results/TP160-support.json) · [w39_week42_lead.py](../../../scripts/w39_week42_lead.py) · [w39_week42_forecasts.py](../../../scripts/w39_week42_forecasts.py) · [TP160-support-panels.csv](../../../docs/exchange/r42/block-08/tables/TP160-support-panels.csv) · [TP160-support-scores.csv](../../../docs/exchange/r42/block-08/tables/TP160-support-scores.csv) · [TP160-support-replay.csv](../../../docs/exchange/r42/block-08/tables/TP160-support-replay.csv) · [TP160-support-calibration.csv](../../../docs/exchange/r42/block-08/tables/TP160-support-calibration.csv) · [Report builder](../../../scripts/r48_reports.py)
