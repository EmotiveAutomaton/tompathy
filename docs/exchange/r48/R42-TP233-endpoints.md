# R42-TP233-endpoints · Do extreme readings add information beyond linear reversion?

**1. Question and prediction.** Do extreme readings add information beyond linear reversion? Seven-day log loss needs .005 nats and a positive writer interval. Withhold at 21 false passes.

**2. Source and size.** Class P. Blog Authorship, previously examined 852-writer opening panel. All measurements remain on Spark. Only untied origins. Counts in the table use future months. Separate endpoint indicators at one and five. Next recorded reading within seven days. low tail, 1100 pairs from 399 writers, change 2.314101 [2.206057, 2.430104]. high tail, 1669 pairs from 459 writers, change -1.666793 [-1.766828, -1.570079]. Elapsed 19.470 seconds.

**3. Registered quantities.**

| days | metric | test | writers | baseline | added | writer gain | lo | hi | false passes | base penalty index | added penalty index |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 7 | log loss | 6224 | 558 | 0.6771726 | 0.6768994 | 0.000162398 | -0.0001690832 | 0.0004906837 | 0 | 2 | 2 |
| 7 | squared error | 6224 | 558 | 2.023905 | 2.023911 | -0.000245711 | -0.002585865 | 0.002197608 | 123 | 2 | 2 |
| 3 | log loss | 5268 | 545 | 0.6787117 | 0.6784938 | 0.000161998 | -0.0001388025 | 0.0004717455 | 0 | 2 | 2 |
| 3 | squared error | 5268 | 545 | 2.019199 | 2.019296 | -8.091305e-05 | -0.002375069 | 0.002244772 | 122 | 2 | 2 |
| 1 | log loss | 3297 | 516 | 0.6776852 | 0.6773085 | -0.0002533224 | -0.001254546 | 0.0007288102 | 0 | 0 | 0 |
| 1 | squared error | 3297 | 516 | 2.015605 | 2.01498 | -0.002099285 | -0.006589106 | 0.002291082 | 0 | 0 | 0 |

**4. Verdict.** **Description.** Refit 200 rotations of the added features per window. Test losses average openings. Paired gains weight writers equally.

**5. Limit.** Exploratory. Intervals use 2,000 writer resamples of fixed predictions. A later opening is required. Deviations can shrink by regression to the mean. No emotion label. No ledger row. Earlier exposures and missing evidence remain in force.

**6. Withholding and release.** Individual records, texts, identities and fitted personal weights stay with the source. All available group statistics are reportable under DC.

**7. Tables and code.** [TP233-endpoints.json](../../../docs/exchange/r42/dec19c/block-189/results/TP233-endpoints.json) · [TOMPATHY_0.3_ENGINE_CAMPAIGN_PACKET_2026-12-19.md](../../../TOMPATHY_0.3_ENGINE_CAMPAIGN_PACKET_2026-12-19.md) · [w39_dec19c_observation.py](../../../scripts/w39_dec19c_observation.py) · [spark_cpu-plan.json](../../../docs/exchange/r42/dec19c/block-189/spark_cpu-plan.json) · [REGISTRATION.md](../../../docs/exchange/r42/dec19c/REGISTRATION.md) · [OBSERVATION.md](../../../docs/exchange/r42/dec19c/OBSERVATION.md) · [RIVALS.md](../../../docs/exchange/r42/dec19c/RIVALS.md) · [Report builder](../../../scripts/r48_reports.py)
