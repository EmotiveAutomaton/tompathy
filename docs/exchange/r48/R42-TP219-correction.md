# R42-TP219-correction · Does practice timing predict preparation and correction after a rule ends?

**1. Question and prediction.** Does practice timing predict preparation and correction after a rule ends? Compare each endpoint with the strongest ordinary development rival. Keep rule removal paired within simulated people and tasks.

**2. Source and size.** Class P. Generated fixtures only, weekend B registration. 1,440 train, 480 development and 480 held generated people. Six unseen tasks, 2,880 removed-arm cases per endpoint and their matched rule-present twins. Elapsed 1.276 seconds.

**3. Registered quantities.**

| endpoint | rival | rival loss | trend loss | gain | low | high | half 1 | half 2 | task | task low | task high | passes / 200 | null lower | null upper | on rate | removed rate |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| prepare | planning | 1.243705 | 1.240523 | 0.003182096 | -0.0001813125 | 0.006508701 | -5.829192e-05 | 0.006422483 | 0.003182096 | 0.001377705 | 0.005453316 | 0 | 0 | 0.01827534 | 0.5871528 | 0.1461806 |
| correct | planning | 0.6570655 | 0.6422529 | 0.01481263 | 0.00696805 | 0.02250972 | 0.01051261 | 0.01911264 | 0.01481263 | 0.01166915 | 0.01836676 | 0 | 0 | 0.01827534 | 0.5472222 | 0.4069444 |

**4. Verdict.** **Constructed check.** Planning won both development comparisons. The late-minus-early contrast saved .00318 nats on preparation [−.00018, .00651] and .01481 on correction [.00697, .02251]. Neither set of 200 matched shuffles passed even once. The preparation halves changed sign. The compliance preparation rate went from .5872 to .1462, and correction from .5472 to .4069.

**5. Limit.** Each row reports person and task intervals from 2,000 resamples of fixed losses. The two final columns give compliance preparation or correction rates. The shuffle intervals are exact binomial bounds. Matching fixes earlier count, last action, skill and vigilance. Neither a calibrated detector nor human ownership was tested. The first interval includes .005. No ledger row. Earlier measurements retain their original status.

**6. Withholding and release.** Individual records, texts, identities and fitted personal weights stay with the source. All available group statistics are reportable under DC.

**7. Tables and code.** [TP219-correction.json](../../../docs/exchange/r42/dec18b/block-165/results/TP219-correction.json) · [TOMPATHY_0.3_ENGINE_WEEK_PACKET_2026-12-18_B.md](../../../TOMPATHY_0.3_ENGINE_WEEK_PACKET_2026-12-18_B.md) · [w39_dec18b_stress.py](../../../scripts/w39_dec18b_stress.py) · [workstation_cpu-plan.json](../../../docs/exchange/r42/dec18b/block-165/workstation_cpu-plan.json) · [SECOND_BLOCK.md](../../../docs/exchange/r42/dec18b/SECOND_BLOCK.md) · [STRESS.md](../../../docs/exchange/r42/dec18b/STRESS.md) · [Report builder](../../../scripts/r48_reports.py)
