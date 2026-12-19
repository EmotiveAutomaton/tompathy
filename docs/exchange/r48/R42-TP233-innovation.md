# R42-TP233-innovation · Does the latest reading predict whether another opening appears?

**1. Question and prediction.** Does the latest reading predict whether another opening appears? Seven-day log loss needs .005 nats and a positive writer interval. Withhold at 21 false passes.

**2. Source and size.** Class P. Blog Authorship, previously examined 852-writer opening panel. All measurements remain on Spark. Only untied origins. Counts in the table use future months. Both fits give each training writer equal total weight. 8790 recorded returns. Add only the current deviation from earlier readings to the posting and reading history. Seven-day gain as writer weight varies with post count to powers 0, .25, .5, .75 and 1 is -0.001390, -0.001261, -0.001165, -0.001091, -0.001032. Elapsed 34.063 seconds.

**3. Registered quantities.**

| days | metric | test | writers | baseline | added | writer gain | lo | hi | false passes | base penalty index | added penalty index |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 7 | log loss | 9763 | 604 | 0.3066641 | 0.3076965 | -0.001390157 | -0.002129904 | -0.000702105 | 0 | 0 | 0 |
| 7 | Brier | 9763 | 604 | 0.08568792 | 0.08585934 | -0.0002774656 | -0.0004726826 | -8.461554e-05 | 0 | 0 | 0 |
| 3 | log loss | 9763 | 604 | 0.5073995 | 0.5073694 | 8.618281e-05 | 3.210167e-05 | 0.000164958 | 0 | 1 | 1 |
| 3 | Brier | 9763 | 604 | 0.1654471 | 0.1654397 | 1.794832e-05 | 7.975561e-06 | 2.748008e-05 | 1 | 0 | 0 |
| 1 | log loss | 9763 | 604 | 0.671552 | 0.6718697 | -0.0003122207 | -0.0006717747 | 3.803892e-05 | 0 | 2 | 2 |
| 1 | Brier | 9763 | 604 | 0.2393423 | 0.2395254 | -0.0002154296 | -0.0003982986 | -4.66024e-05 | 2 | 0 | 0 |

**4. Verdict.** **Description.** Refit 200 rotations of the added features per window. Test losses average openings. Paired gains weight writers equally.

**5. Limit.** Exploratory. Intervals use 2,000 writer resamples of fixed predictions. Missing posts can reflect the limits of the archive. No inference about actual silence. No ledger row. Earlier exposures and missing evidence remain in force.

**6. Withholding and release.** Individual records, texts, identities and fitted personal weights stay with the source. All available group statistics are reportable under DC.

**7. Tables and code.** [TP233-innovation.json](../../../docs/exchange/r42/dec19c/block-194/results/TP233-innovation.json) · [TOMPATHY_0.3_ENGINE_CAMPAIGN_PACKET_2026-12-19.md](../../../TOMPATHY_0.3_ENGINE_CAMPAIGN_PACKET_2026-12-19.md) · [w39_dec19c_observation.py](../../../scripts/w39_dec19c_observation.py) · [spark_cpu-plan.json](../../../docs/exchange/r42/dec19c/block-194/spark_cpu-plan.json) · [REGISTRATION.md](../../../docs/exchange/r42/dec19c/REGISTRATION.md) · [OBSERVATION.md](../../../docs/exchange/r42/dec19c/OBSERVATION.md) · [RIVALS.md](../../../docs/exchange/r42/dec19c/RIVALS.md) · [NEXT.md](../../../docs/exchange/r42/dec19c/NEXT.md) · [Report builder](../../../scripts/r48_reports.py)
