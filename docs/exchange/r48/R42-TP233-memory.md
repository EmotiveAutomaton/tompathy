# R42-TP233-memory · Does decaying history help beyond the latest reading and a running average?

**1. Question and prediction.** Does decaying history help beyond the latest reading and a running average? Require .005 nats and positive lower limit for the first seven-day binary forecast.

**2. Source and size.** Class P. Previously exposed Blog Authorship panel, fixed TP233-opening scores and dates. 852 writers before exclusions. Counts condition on an observed later opening. Elapsed 36.442 seconds.

**3. Registered quantities.**

| lag | days | target | test | writers | history loss | with decay | writer gain | lo | hi | false passes | fixed singletons | history penalty index | memory penalty index |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | 7 | above training mean | 6224 | 558 | 0.6771726 | 0.6766785 | -0.0002714421 | -0.001308884 | 0.0008091831 | 0 | 477 | 2 | 0 |
| 1 | 7 | level | 6224 | 558 | 2.023905 | 2.019807 | 0.002048985 | -0.003513653 | 0.007697962 | 178 | 477 | 2 | 0 |
| 2 | 7 | above training mean | 3935 | 475 | 0.6828083 | 0.6778902 | 0.003984346 | -0.000423554 | 0.00779101 | 101 | 269 | 3 | 2 |
| 2 | 7 | level | 3935 | 475 | 1.984152 | 1.981201 | 0.003749132 | -0.0008388128 | 0.008324232 | 149 | 269 | 2 | 2 |
| 3 | 7 | above training mean | 2331 | 345 | 0.6759933 | 0.6758289 | -0.0003517372 | -0.001124927 | 0.0003990426 | 0 | 271 | 2 | 2 |
| 3 | 7 | level | 2331 | 345 | 1.939528 | 1.939056 | -0.001857198 | -0.00616487 | 0.002304749 | 152 | 271 | 2 | 2 |
| 1 | 1 | above training mean | 3297 | 516 | 0.6776852 | 0.677074 | 0.0008118654 | -0.000181782 | 0.001859189 | 7 | 277 | 0 | 0 |
| 1 | 1 | level | 3297 | 516 | 2.015605 | 2.010996 | 0.004705927 | -0.0007985828 | 0.01017511 | 167 | 277 | 0 | 0 |
| 1 | 3 | above training mean | 5268 | 545 | 0.6787117 | 0.6786481 | -0.0005454005 | -0.001910676 | 0.0008048951 | 0 | 346 | 2 | 0 |
| 1 | 3 | level | 5268 | 545 | 2.019199 | 2.016605 | 0.001499733 | -0.004587758 | 0.007763736 | 171 | 346 | 2 | 1 |
| 2 | 3 | above training mean | 2224 | 402 | 0.6760336 | 0.6753186 | 0.0001406151 | -0.001447734 | 0.001700179 | 0 | 274 | 2 | 2 |
| 2 | 3 | level | 2224 | 402 | 1.947099 | 1.94563 | -0.004844634 | -0.01236456 | 0.002474963 | 96 | 274 | 0 | 0 |
| 3 | 3 | above training mean | 667 | 162 | 0.6796317 | 0.6798222 | 0.0003545167 | -0.0007242738 | 0.001419293 | 0 | 222 | 3 | 3 |
| 3 | 3 | level | 667 | 162 | 1.774078 | 1.798401 | -0.001092827 | -0.03897893 | 0.04121803 | 39 | 222 | 2 | 3 |

**4. Verdict.** **Description.** Compare timing and running history with four jointly fitted recency features. Each clock has 200 within-writer and period rotations.

**5. Limit.** Exploratory. Only the recency features rotate. At 21 false passes the corresponding screen is void. Two thousand paired resamples of writers on fixed forecasts. No human emotion inference. No ledger row. Earlier exposures and missing evidence remain in force.

**6. Withholding and release.** Individual records, texts, identities and fitted personal weights stay with the source. All available group statistics are reportable under DC.

**7. Tables and code.** [TP233-memory.json](../../../docs/exchange/r42/dec19c/block-183/results/TP233-memory.json) · [TOMPATHY_0.3_ENGINE_CAMPAIGN_PACKET_2026-12-19.md](../../../TOMPATHY_0.3_ENGINE_CAMPAIGN_PACKET_2026-12-19.md) · [w39_dec19c_memory.py](../../../scripts/w39_dec19c_memory.py) · [spark_cpu-plan.json](../../../docs/exchange/r42/dec19c/block-183/spark_cpu-plan.json) · [REGISTRATION.md](../../../docs/exchange/r42/dec19c/REGISTRATION.md) · [MEMORY.md](../../../docs/exchange/r42/dec19c/MEMORY.md) · [Report builder](../../../scripts/r48_reports.py)
