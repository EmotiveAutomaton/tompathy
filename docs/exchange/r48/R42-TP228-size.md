# R42-TP228-size · Do explicit length measures help when both text representations remain?

**1. Question and prediction.** Do explicit length measures help when both text representations remain? Full forecast must save .005 nats with a positive lower endpoint. Void at 21 false passes.

**2. Source and size.** Class P. LMArena Arena Human Preference 55K, Apache 2.0. Two previously studied conversation panels. Decisive ballots on distinct usable pairs only. Subsets and splits overlap. Elapsed 2391.891 seconds.

**3. Registered quantities.**

| split | subset | decisions | groups | reduced nats | full nats | gain | lo | hi | false passes |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| draw | all | 13784 | 13010 | 0.6018372 | 0.6009992 | 0.0008380324 | 6.086503e-05 | 0.001524341 | 0 |
| draw | at most 2048 | 9693 | 9086 | 0.5913384 | 0.590548 | 0.0007903946 | -9.939189e-05 | 0.001728762 | unavailable |
| draw | multi | 1841 | 1822 | 0.6246452 | 0.6246557 | -1.051981e-05 | -0.001822164 | 0.001820047 | unavailable |
| draw | over 2048 | 4091 | 4009 | 0.6267126 | 0.6257617 | 0.0009509029 | -0.0002363339 | 0.002138713 | unavailable |
| draw | single | 11943 | 11214 | 0.5983214 | 0.5973526 | 0.0009688358 | 0.000160998 | 0.001718082 | unavailable |
| draw | unseen prompt | 12667 | 12340 | 0.6008907 | 0.5996941 | 0.001196607 | 0.0004590407 | 0.001892797 | unavailable |
| pooled | all | 5422 | 4941 | 0.6132289 | 0.612422 | 0.0008068314 | -0.0001643213 | 0.001795378 | 0 |
| pooled | at most 2048 | 3794 | 3410 | 0.6052362 | 0.6048476 | 0.0003885719 | -0.0007971551 | 0.001558359 | unavailable |
| pooled | multi | 693 | 675 | 0.6264253 | 0.6264453 | -1.998611e-05 | -0.002574594 | 0.002363401 | unavailable |
| pooled | over 2048 | 1628 | 1579 | 0.6318556 | 0.630074 | 0.001781571 | 0.000206236 | 0.003343286 | unavailable |
| pooled | single | 4729 | 4272 | 0.611295 | 0.610367 | 0.0009279954 | -7.921829e-05 | 0.002001128 | unavailable |
| pooled | unseen prompt | 5422 | 4941 | 0.6132289 | 0.612422 | 0.0008068314 | -0.0001643213 | 0.001795378 | unavailable |

**4. Verdict.** **Description.** Compare the saved full forecast to a refitted reduced model. Retune 200 sign controls per split on the omitted block only.

**5. Limit.** Exploratory. Fixed-forecast 95% intervals resample prompt groups 2,000 times. Correlated cues can substitute for each other. No causal or welfare claim. No ledger row. Earlier exposures and missing evidence remain in force.

**6. Withholding and release.** Individual records, texts, identities and fitted personal weights stay with the source. All available group statistics are reportable under DC.

**7. Tables and code.** [TP228-size.json](../../../docs/exchange/r42/dec19c/block-197/results/TP228-size.json) · [TOMPATHY_0.3_ENGINE_CAMPAIGN_PACKET_2026-12-19.md](../../../TOMPATHY_0.3_ENGINE_CAMPAIGN_PACKET_2026-12-19.md) · [w39_dec19c_omission.py](../../../scripts/w39_dec19c_omission.py) · [spark_cpu-plan.json](../../../docs/exchange/r42/dec19c/block-197/spark_cpu-plan.json) · [REGISTRATION.md](../../../docs/exchange/r42/dec19c/REGISTRATION.md) · [RESERVE.md](../../../docs/exchange/r42/dec19c/RESERVE.md) · [Report builder](../../../scripts/r48_reports.py)
