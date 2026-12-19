# R42-TP233-balanced · Does the latest reading predict whether another opening appears?

**1. Question and prediction.** Does the latest reading predict whether another opening appears? Seven-day log loss needs .005 nats and a positive writer interval. Withhold at 21 false passes.

**2. Source and size.** Class P. Blog Authorship, previously examined 852-writer opening panel. All measurements remain on Spark. Only untied origins. Counts in the table use future months. Both fits give each training writer equal total weight. 8790 recorded returns in the seven-day test window. Calendar and posting history versus adding readings. Elapsed 31.802 seconds.

**3. Registered quantities.**

| days | metric | test | writers | baseline | added | writer gain | lo | hi | false passes | base penalty index | added penalty index |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 7 | log loss | 9763 | 604 | 0.3241338 | 0.3254233 | 0.005011434 | 0.0008443694 | 0.0093872 | 0 | 2 | 2 |
| 7 | Brier | 9763 | 604 | 0.09002329 | 0.09045008 | 0.002258985 | 0.0008196328 | 0.003860771 | 0 | 0 | 0 |
| 3 | log loss | 9763 | 604 | 0.5354325 | 0.5378854 | 0.003251077 | -8.919724e-05 | 0.006564044 | 0 | 2 | 1 |
| 3 | Brier | 9763 | 604 | 0.1757237 | 0.1767155 | 0.001242704 | 4.510237e-05 | 0.002411603 | 0 | 0 | 0 |
| 1 | log loss | 9763 | 604 | 0.6962192 | 0.6965297 | -0.006824031 | -0.009720641 | -0.00390351 | 0 | 2 | 3 |
| 1 | Brier | 9763 | 604 | 0.2516845 | 0.2520164 | -0.0001656554 | -0.0009878433 | 0.0006125243 | 0 | 1 | 2 |

**4. Verdict.** **Description.** Refit 200 rotations of the added features per window. Test losses average openings. Paired gains weight writers equally.

**5. Limit.** Exploratory. Intervals use 2,000 writer resamples of fixed predictions. Missing posts can reflect the limits of the archive. No inference about actual silence. No ledger row. Earlier exposures and missing evidence remain in force.

**6. Withholding and release.** Individual records, texts, identities and fitted personal weights stay with the source. All available group statistics are reportable under DC.

**7. Tables and code.** [TP233-balanced.json](../../../docs/exchange/r42/dec19c/block-189/results/TP233-balanced.json) · [TOMPATHY_0.3_ENGINE_CAMPAIGN_PACKET_2026-12-19.md](../../../TOMPATHY_0.3_ENGINE_CAMPAIGN_PACKET_2026-12-19.md) · [w39_dec19c_observation.py](../../../scripts/w39_dec19c_observation.py) · [spark_cpu-plan.json](../../../docs/exchange/r42/dec19c/block-189/spark_cpu-plan.json) · [REGISTRATION.md](../../../docs/exchange/r42/dec19c/REGISTRATION.md) · [OBSERVATION.md](../../../docs/exchange/r42/dec19c/OBSERVATION.md) · [RIVALS.md](../../../docs/exchange/r42/dec19c/RIVALS.md) · [Report builder](../../../scripts/r48_reports.py)
