# R42-TP233-hazard · Does the latest reading predict whether another opening appears?

**1. Question and prediction.** Does the latest reading predict whether another opening appears? Seven-day log loss needs .005 nats and a positive writer interval. Withhold at 21 false passes.

**2. Source and size.** Class P. Blog Authorship, previously examined 852-writer opening panel. All measurements remain on Spark. Only untied origins. Counts in the table use future months. Both fits give each training writer equal total weight. Logistic probabilities for both losses. The control includes recent posting counts and the share of short completed gaps. 8790 recorded returns in the seven-day test window. Calendar and posting history versus adding readings. Seven-day gain as writer weight varies with post count to powers 0, .25, .5, .75 and 1 is -0.001496, -0.001227, -0.001061, -0.000953, -0.000874. Elapsed 107.240 seconds.

**3. Registered quantities.**

| days | metric | test | writers | baseline | added | writer gain | lo | hi | false passes | base penalty index | added penalty index |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 7 | log loss | 9763 | 604 | 0.3019708 | 0.3028451 | -0.001496215 | -0.002950094 | -0.0001645506 | 0 | 0 | 0 |
| 7 | Brier | 9763 | 604 | 0.0853741 | 0.08558937 | -0.0003791454 | -0.0009025859 | 0.0001343573 | 9 | 0 | 0 |
| 3 | log loss | 9763 | 604 | 0.505037 | 0.5052791 | -2.632579e-05 | -0.0004138237 | 0.0003827541 | 0 | 0 | 0 |
| 3 | Brier | 9763 | 604 | 0.1645976 | 0.1646964 | -1.885264e-05 | -0.000189029 | 0.000158018 | 0 | 0 | 0 |
| 1 | log loss | 9763 | 604 | 0.6718583 | 0.6718611 | -6.0663e-05 | -0.0003180485 | 0.0002307958 | 0 | 0 | 0 |
| 1 | Brier | 9763 | 604 | 0.2398505 | 0.2398509 | -3.126548e-05 | -0.000150823 | 0.0001042017 | 9 | 0 | 0 |

**4. Verdict.** **Description.** Refit 200 rotations of the added features per window. Test losses average openings. Paired gains weight writers equally.

**5. Limit.** Exploratory. Intervals use 2,000 writer resamples of fixed predictions. Missing posts can reflect the limits of the archive. No inference about actual silence. No ledger row. Earlier exposures and missing evidence remain in force.

**6. Withholding and release.** Individual records, texts, identities and fitted personal weights stay with the source. All available group statistics are reportable under DC.

**7. Tables and code.** [TP233-hazard.json](../../../docs/exchange/r42/dec19c/block-194/results/TP233-hazard.json) · [TOMPATHY_0.3_ENGINE_CAMPAIGN_PACKET_2026-12-19.md](../../../TOMPATHY_0.3_ENGINE_CAMPAIGN_PACKET_2026-12-19.md) · [w39_dec19c_observation.py](../../../scripts/w39_dec19c_observation.py) · [spark_cpu-plan.json](../../../docs/exchange/r42/dec19c/block-194/spark_cpu-plan.json) · [REGISTRATION.md](../../../docs/exchange/r42/dec19c/REGISTRATION.md) · [OBSERVATION.md](../../../docs/exchange/r42/dec19c/OBSERVATION.md) · [RIVALS.md](../../../docs/exchange/r42/dec19c/RIVALS.md) · [NEXT.md](../../../docs/exchange/r42/dec19c/NEXT.md) · [Report builder](../../../scripts/r48_reports.py)
