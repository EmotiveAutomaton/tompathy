# R42-TP233-rebound · Do extreme readings add information beyond linear reversion?

**1. Question and prediction.** Do extreme readings add information beyond linear reversion? Seven-day log loss needs .005 nats and a positive writer interval. Withhold at 21 false passes.

**2. Source and size.** Class P. Blog Authorship, previously examined 852-writer opening panel. All measurements remain on Spark. Only untied origins. Counts in the table use future months. Next recorded reading within seven days. low withheld for sparse coverage. high withheld for sparse coverage. Elapsed 19.292 seconds.

**3. Registered quantities.**

| days | metric | test | writers | baseline | added | writer gain | lo | hi | false passes | base penalty index | added penalty index |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 7 | log loss | 6224 | 558 | 0.6771726 | 0.6771726 | 0 | 0 | 0 | 0 | 2 | 2 |
| 7 | squared error | 6224 | 558 | 2.023905 | 2.023905 | 0 | 0 | 0 | 0 | 2 | 2 |
| 3 | log loss | 5268 | 545 | 0.6787117 | 0.6787117 | 0 | 0 | 0 | 0 | 2 | 2 |
| 3 | squared error | 5268 | 545 | 2.019199 | 2.019199 | 0 | 0 | 0 | 0 | 2 | 2 |
| 1 | log loss | 3297 | 516 | 0.6776852 | 0.6776852 | 0 | 0 | 0 | 0 | 0 | 0 |
| 1 | squared error | 3297 | 516 | 2.015605 | 2.015605 | 0 | 0 | 0 | 0 | 0 | 0 |

**4. Verdict.** **Description.** Refit 200 rotations of the added features per window. Test losses average openings. Paired gains weight writers equally.

**5. Limit.** Exploratory. Intervals use 2,000 writer resamples of fixed predictions. A later opening is required. Deviations can shrink by regression to the mean. No emotion label. No ledger row. Earlier exposures and missing evidence remain in force.

**6. Withholding and release.** Individual records, texts, identities and fitted personal weights stay with the source. All available group statistics are reportable under DC.

**7. Tables and code.** [TP233-rebound.json](../../../docs/exchange/r42/dec19c/block-188/results/TP233-rebound.json) · [TOMPATHY_0.3_ENGINE_CAMPAIGN_PACKET_2026-12-19.md](../../../TOMPATHY_0.3_ENGINE_CAMPAIGN_PACKET_2026-12-19.md) · [w39_dec19c_observation.py](../../../scripts/w39_dec19c_observation.py) · [spark_cpu-plan.json](../../../docs/exchange/r42/dec19c/block-188/spark_cpu-plan.json) · [REGISTRATION.md](../../../docs/exchange/r42/dec19c/REGISTRATION.md) · [OBSERVATION.md](../../../docs/exchange/r42/dec19c/OBSERVATION.md) · [Report builder](../../../scripts/r48_reports.py)
