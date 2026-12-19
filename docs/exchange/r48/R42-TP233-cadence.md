# R42-TP233-cadence · Does the latest reading predict whether another opening appears?

**1. Question and prediction.** Does the latest reading predict whether another opening appears? Seven-day log loss needs .005 nats and a positive writer interval. Withhold at 21 false passes.

**2. Source and size.** Class P. Blog Authorship, previously examined 852-writer opening panel. All measurements remain on Spark. Only untied origins. Counts in the table use future months. Both fits give each training writer equal total weight. The control includes recent posting counts and the share of short completed gaps. 8790 recorded returns in the seven-day test window. Calendar and posting history versus adding readings. Seven-day gain as writer weight varies with post count to powers 0, .25, .5, .75 and 1 is -0.001304, -0.001190, -0.001099, -0.001013, -0.000919. Elapsed 34.959 seconds.

**3. Registered quantities.**

| days | metric | test | writers | baseline | added | writer gain | lo | hi | false passes | base penalty index | added penalty index |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 7 | log loss | 9763 | 604 | 0.306575 | 0.3074942 | -0.001303703 | -0.002326175 | -0.0004083926 | 0 | 0 | 0 |
| 7 | Brier | 9763 | 604 | 0.0856125 | 0.08581953 | -0.0002676851 | -0.0005486739 | 5.668925e-06 | 1 | 0 | 0 |
| 3 | log loss | 9763 | 604 | 0.5070886 | 0.5073495 | 2.121261e-05 | -0.0003409261 | 0.000363348 | 0 | 1 | 1 |
| 3 | Brier | 9763 | 604 | 0.1651347 | 0.1654292 | 3.382405e-05 | -0.0002511001 | 0.0002927736 | 0 | 1 | 0 |
| 1 | log loss | 9763 | 604 | 0.6717788 | 0.671698 | 5.900053e-05 | -0.000234076 | 0.0003662864 | 0 | 2 | 2 |
| 1 | Brier | 9763 | 604 | 0.2394043 | 0.2394105 | -4.22401e-05 | -0.0001640914 | 8.107385e-05 | 3 | 0 | 0 |

**4. Verdict.** **Description.** Refit 200 rotations of the added features per window. Test losses average openings. Paired gains weight writers equally.

**5. Limit.** Exploratory. Intervals use 2,000 writer resamples of fixed predictions. Missing posts can reflect the limits of the archive. No inference about actual silence. No ledger row. Earlier exposures and missing evidence remain in force.

**6. Withholding and release.** Individual records, texts, identities and fitted personal weights stay with the source. All available group statistics are reportable under DC.

**7. Tables and code.** [TP233-cadence.json](../../../docs/exchange/r42/dec19c/block-194/results/TP233-cadence.json) · [TOMPATHY_0.3_ENGINE_CAMPAIGN_PACKET_2026-12-19.md](../../../TOMPATHY_0.3_ENGINE_CAMPAIGN_PACKET_2026-12-19.md) · [w39_dec19c_observation.py](../../../scripts/w39_dec19c_observation.py) · [spark_cpu-plan.json](../../../docs/exchange/r42/dec19c/block-194/spark_cpu-plan.json) · [REGISTRATION.md](../../../docs/exchange/r42/dec19c/REGISTRATION.md) · [OBSERVATION.md](../../../docs/exchange/r42/dec19c/OBSERVATION.md) · [RIVALS.md](../../../docs/exchange/r42/dec19c/RIVALS.md) · [NEXT.md](../../../docs/exchange/r42/dec19c/NEXT.md) · [Report builder](../../../scripts/r48_reports.py)
