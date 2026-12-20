# R42-TP228-subwords · What do character trigrams add beyond words and style?

**1. Question and prediction.** What do character trigrams add beyond words and style? Full forecast must save .005 nats with a positive lower endpoint. Void at 21 false passes.

**2. Source and size.** Class P. LMArena Arena Human Preference 55K, Apache 2.0. Two previously studied conversation panels. Decisive ballots on distinct usable pairs only. Subsets and splits overlap. Elapsed 2546.932 seconds.

**3. Registered quantities.**

| split | subset | decisions | groups | reduced nats | full nats | gain | lo | hi | false passes |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| draw | all | 13784 | 13010 | 0.602812 | 0.6009992 | 0.001812839 | 0.001036694 | 0.00257997 | 0 |
| draw | at most 2048 | 9693 | 9086 | 0.5921093 | 0.590548 | 0.001561277 | 0.0006262456 | 0.002521387 | unavailable |
| draw | multi | 1841 | 1822 | 0.6281155 | 0.6246557 | 0.003459832 | 0.001257167 | 0.005428914 | unavailable |
| draw | over 2048 | 4091 | 4009 | 0.6281706 | 0.6257617 | 0.002408877 | 0.001096708 | 0.003774838 | unavailable |
| draw | single | 11943 | 11214 | 0.5989115 | 0.5973526 | 0.001558957 | 0.0007003543 | 0.002400123 | unavailable |
| draw | unseen prompt | 12667 | 12340 | 0.6013816 | 0.5996941 | 0.001687514 | 0.0008904617 | 0.002450787 | unavailable |
| pooled | all | 5422 | 4941 | 0.6147515 | 0.612422 | 0.002329485 | 0.000950746 | 0.003682727 | 0 |
| pooled | at most 2048 | 3794 | 3410 | 0.60643 | 0.6048476 | 0.001582447 | -7.616676e-05 | 0.00323751 | unavailable |
| pooled | multi | 693 | 675 | 0.6301614 | 0.6264453 | 0.003716023 | 0.0001267589 | 0.007367419 | unavailable |
| pooled | over 2048 | 1628 | 1579 | 0.6341444 | 0.630074 | 0.004070434 | 0.001755554 | 0.006357879 | unavailable |
| pooled | single | 4729 | 4272 | 0.6124933 | 0.610367 | 0.002126299 | 0.0007065058 | 0.003504623 | unavailable |
| pooled | unseen prompt | 5422 | 4941 | 0.6147515 | 0.612422 | 0.002329485 | 0.000950746 | 0.003682727 | unavailable |

**4. Verdict.** **Description.** Compare the saved full forecast to a refitted reduced model. Retune 200 sign controls per split on the omitted block only.

**5. Limit.** Exploratory. Fixed-forecast 95% intervals resample prompt groups 2,000 times. Correlated cues can substitute for each other. No causal or welfare claim. No ledger row. Earlier exposures and missing evidence remain in force.

**6. Withholding and release.** Individual records, texts, identities and fitted personal weights stay with the source. All available group statistics are reportable under DC.

**7. Tables and code.** [TP228-subwords.json](../../../docs/exchange/r42/dec19c/block-197/results/TP228-subwords.json) · [TOMPATHY_0.3_ENGINE_CAMPAIGN_PACKET_2026-12-19.md](../../../TOMPATHY_0.3_ENGINE_CAMPAIGN_PACKET_2026-12-19.md) · [w39_dec19c_omission.py](../../../scripts/w39_dec19c_omission.py) · [spark_cpu-plan.json](../../../docs/exchange/r42/dec19c/block-197/spark_cpu-plan.json) · [REGISTRATION.md](../../../docs/exchange/r42/dec19c/REGISTRATION.md) · [RESERVE.md](../../../docs/exchange/r42/dec19c/RESERVE.md) · [Report builder](../../../scripts/r48_reports.py)
