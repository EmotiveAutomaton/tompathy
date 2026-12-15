# R42-TP168-TP160-support · Does the plain-feature advantage repeat in both halves of the need-support sample?

**1. Question and prediction.** Does the plain-feature advantage repeat in both halves of the need-support sample? Split only the original eligible writers, retaining each writer's records and forecast fold. Each half keeps the original fold assignments and refits the plain comparison using its training writers. The workstation holds the source calibration.

**2. Source and size.** Class P. Foundational Tests of the Need-Support Model, same roster as TP160-support. 1,104 writers in two groups of 552.

**3. Registered quantities.**

| Half | Writers | Corrected lead | Lower 95% | Upper 95% | Shuffle passes of 200 | Trails verdict |
| --- | --- | --- | --- | --- | --- | --- |
| 0 | 552 | -0.2319061 | -0.3054869 | -0.1597005 | 0 | met |
| 1 | 552 | -0.1792765 | -0.250974 | -0.1086949 | 0 | met |

**4. Verdict.** **both halves met the trails rule.** The readings trailed length and pleasantness in both writer halves.

**5. Limit.** Both halves reuse the original held-out forecast and split the same source population. The original registered source result and calibrated margin are in the parent report.

**6. Withholding and release.** Individual records, texts, identities and fitted personal weights stay with the source. All available group statistics are reportable under DC.

**7. Tables and code.** [TP168-TP160-support.json](../../../docs/exchange/r42/block-64/results/TP168-TP160-support.json) · [TP160-support.json](../../../docs/exchange/r42/block-08/results/TP160-support.json) · [w39_week42_event_forecast_halves.py](../../../scripts/w39_week42_event_forecast_halves.py) · [Report builder](../../../scripts/r48_reports.py)
