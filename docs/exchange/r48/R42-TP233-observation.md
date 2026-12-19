# R42-TP233-observation · Does the latest reading predict whether another opening appears?

**1. Question and prediction.** Does the latest reading predict whether another opening appears? Seven-day log loss needs .005 nats and a positive writer interval. Withhold at 21 false passes.

**2. Source and size.** Class P. Blog Authorship, previously examined 852-writer opening panel. All measurements remain on Spark. Only untied origins. Counts in the table use future months. 8790 recorded returns in the seven-day test window. Calendar and posting history versus adding readings. Elapsed 30.220 seconds.

**3. Registered quantities.**

| days | metric | test | writers | baseline | added | writer gain | lo | hi | false passes | base penalty index | added penalty index |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 7 | log loss | 9763 | 604 | 0.3167257 | 0.3218723 | 0.005236123 | -0.001560921 | 0.01240862 | 0 | 3 | 2 |
| 7 | Brier | 9763 | 604 | 0.08867774 | 0.08881103 | 0.0005926239 | 2.631114e-05 | 0.001265682 | 0 | 0 | 0 |
| 3 | log loss | 9763 | 604 | 0.5255293 | 0.5260206 | 0.001160839 | -0.0006487391 | 0.003688609 | 0 | 2 | 2 |
| 3 | Brier | 9763 | 604 | 0.1715552 | 0.1722133 | 0.0006013144 | -0.0001482119 | 0.001433074 | 0 | 2 | 1 |
| 1 | log loss | 9763 | 604 | 0.6922522 | 0.6923432 | -9.634443e-05 | -0.0001877623 | -9.230446e-06 | 0 | 3 | 3 |
| 1 | Brier | 9763 | 604 | 0.2486991 | 0.2489033 | -0.0001403386 | -0.000455818 | 0.0001739419 | 1 | 2 | 2 |

**4. Verdict.** **Description.** Refit 200 rotations of the added features per window. Test losses average openings. Paired gains weight writers equally.

**5. Limit.** Exploratory. Intervals use 2,000 writer resamples of fixed predictions. Missing posts can reflect the limits of the archive. No inference about actual silence. No ledger row. Earlier exposures and missing evidence remain in force.

**6. Withholding and release.** Individual records, texts, identities and fitted personal weights stay with the source. All available group statistics are reportable under DC.

**7. Tables and code.** [TP233-observation.json](../../../docs/exchange/r42/dec19c/block-188/results/TP233-observation.json) · [TOMPATHY_0.3_ENGINE_CAMPAIGN_PACKET_2026-12-19.md](../../../TOMPATHY_0.3_ENGINE_CAMPAIGN_PACKET_2026-12-19.md) · [w39_dec19c_observation.py](../../../scripts/w39_dec19c_observation.py) · [spark_cpu-plan.json](../../../docs/exchange/r42/dec19c/block-188/spark_cpu-plan.json) · [REGISTRATION.md](../../../docs/exchange/r42/dec19c/REGISTRATION.md) · [OBSERVATION.md](../../../docs/exchange/r42/dec19c/OBSERVATION.md) · [Report builder](../../../scripts/r48_reports.py)
