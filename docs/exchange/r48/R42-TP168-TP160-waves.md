# R42-TP168-TP160-waves · Does the added predictive skill repeat in both groups of Worry Waves writers?

**1. Question and prediction.** Does the added predictive skill repeat in both groups of Worry Waves writers? Split only the original eligible writers, retaining each writer's records and forecast fold. Each half keeps the original fold assignments and refits the plain comparison using its training writers. The workstation holds the source calibration.

**2. Source and size.** Class P. Real World Worry Waves, original sample with observed event pleasantness. The outcomes are the registered self-reports. 511 writers, split into 255 and 256. Each writer belongs to one half.

**3. Registered quantities.**

| Half | Writers | Texts | Added skill | Lower 95% | Upper 95% | Corrected lead | Lower 95% | Upper 95% | Original added-skill rule |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 0 | 255 | 1794 | 0.06554618 | 0.03218892 | 0.09098739 | 0.06038176 | -0.005689328 | 0.1193595 | met |
| 1 | 256 | 1786 | 0.09157142 | 0.05430233 | 0.1199011 | 0.1189744 | 0.0672392 | 0.1635463 | met |

**4. Verdict.** **positive increment in both halves.** Added skill was .066 [.032, .091] and .092 [.054, .120]. Both intervals cleared zero. The corrected lead interval included zero in the first half.

**5. Limit.** The split uses the same 511 eligible writers. The source-specific added-skill simulation could not set a margin. These intervals establish direction under the original split rule only. The original combined comparison used the same eligible writers. The separate 1,152-writer narrative study used different inclusion criteria.

**6. Withholding and release.** Individual records, texts, identities and fitted personal weights stay with the source. All available group statistics are reportable under DC.

**7. Tables and code.** [TP168-TP160-waves.json](../../../docs/exchange/r42/block-64/results/TP168-TP160-waves.json) · [TP160-waves.json](../../../docs/exchange/r42/block-08/results/TP160-waves.json) · [w39_week42_event_forecast_halves.py](../../../scripts/w39_week42_event_forecast_halves.py) · [Report builder](../../../scripts/r48_reports.py)
