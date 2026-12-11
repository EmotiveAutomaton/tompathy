# R42-TP160-waves · Do these readings predict outside ratings beyond length and pleasantness?

**1. Question and prediction.** Do these readings predict outside ratings beyond length and pleasantness? Use original held-out forecasts, the supplied corrected lead and its source calibration. Keep the original folds and report all controls.

**2. Source and size.** Class P. Real World Worry Waves, released reports and ratings. 511 writers with observed event pleasantness, each with 21 outside scores. Their forecasts retain the original folds from the full 1,152-writer panel.

**3. Registered quantities.**

| Quantity | Estimate | Lower 95% | Upper 95% | Passes / 200 shuffles |
| --- | --- | --- | --- | --- |
| lead | 0.07417235 | 0.02948887 | 0.1170682 | 0 |
| lead_corrected | 0.0727103 | 0.02759693 | 0.1159755 | 0 |
| adds | 0.07604184 | 0.04941613 | 0.09864674 | 4 |

**4. Verdict.** **kept.** The registered word was kept. The mean lead was 0.07417 (95% interval 0.02949 to 0.11707), and its corrected value was 0.07271 (95% interval 0.02760 to 0.11598). The lead and corrected-lead controls passed on 0/200 and 0/200 shuffles. The source margins were 0.133747 and 0.129428. The corrected interval was above zero. The nonlinear lead also cleared zero. The length replay was void at its margin because 38/200 shuffles passed. The nonlinear adds comparison was void with 29/200 shuffles passing.

**5. Limit.** The reported comparison is restricted to the 511 writers with an observed event rating. Earlier full-panel scores use 1,152 writers, so their numerical difference from this replay combines a sample change with the changed comparison. Both readers may share error. The historical source is outside the five-source handoff claim. The original Round 41 topic-and-tag comparison and its length replay are printed for every outcome.

**6. Withholding and release.** Individual records, texts, identities and fitted personal weights stay with the source. All available group statistics are reportable under DC.

**7. Tables and code.** [TP160-waves.json](../../../docs/exchange/r42/block-08/results/TP160-waves.json) · [w39_week42_lead.py](../../../scripts/w39_week42_lead.py) · [w39_week42_forecasts.py](../../../scripts/w39_week42_forecasts.py) · [TP160-waves-panels.csv](../../../docs/exchange/r42/block-08/tables/TP160-waves-panels.csv) · [TP160-waves-scores.csv](../../../docs/exchange/r42/block-08/tables/TP160-waves-scores.csv) · [TP160-waves-replay.csv](../../../docs/exchange/r42/block-08/tables/TP160-waves-replay.csv) · [TP160-waves-calibration.csv](../../../docs/exchange/r42/block-08/tables/TP160-waves-calibration.csv) · [Report builder](../../../scripts/r48_reports.py)
