# R42-TP228-layout · Does visible formatting contribute after controlling for length and text?

**1. Question and prediction.** Does visible formatting contribute after controlling for length and text? Full forecast must save .005 nats with a positive lower endpoint. Void at 21 false passes.

**2. Source and size.** Class P. LMArena Arena Human Preference 55K, Apache 2.0. Two previously studied conversation panels. Decisive ballots on distinct usable pairs only. Subsets and splits overlap. Elapsed 2390.418 seconds.

**3. Registered quantities.**

| split | subset | decisions | groups | reduced nats | full nats | gain | lo | hi | false passes |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| draw | all | 13784 | 13010 | 0.604656 | 0.6009992 | 0.003656821 | 0.001972262 | 0.00542441 | 0 |
| draw | at most 2048 | 9693 | 9086 | 0.5934675 | 0.590548 | 0.002919469 | 0.0008478007 | 0.004930073 | unavailable |
| draw | multi | 1841 | 1822 | 0.6233046 | 0.6246557 | -0.001351099 | -0.005705257 | 0.002928607 | unavailable |
| draw | over 2048 | 4091 | 4009 | 0.6311656 | 0.6257617 | 0.005403863 | 0.002194402 | 0.008702526 | unavailable |
| draw | single | 11943 | 11214 | 0.6017814 | 0.5973526 | 0.004428786 | 0.002504094 | 0.006380312 | unavailable |
| draw | unseen prompt | 12667 | 12340 | 0.6036227 | 0.5996941 | 0.003928571 | 0.002185786 | 0.005710998 | unavailable |
| pooled | all | 5422 | 4941 | 0.6187911 | 0.612422 | 0.006369024 | 0.002876209 | 0.009859281 | 0 |
| pooled | at most 2048 | 3794 | 3410 | 0.6110484 | 0.6048476 | 0.006200769 | 0.001722746 | 0.01043101 | unavailable |
| pooled | multi | 693 | 675 | 0.6306125 | 0.6264453 | 0.004167165 | -0.004436936 | 0.01283649 | unavailable |
| pooled | over 2048 | 1628 | 1579 | 0.6368351 | 0.630074 | 0.006761137 | 0.0004900254 | 0.01341283 | unavailable |
| pooled | single | 4729 | 4272 | 0.6170587 | 0.610367 | 0.00669169 | 0.002698529 | 0.01076262 | unavailable |
| pooled | unseen prompt | 5422 | 4941 | 0.6187911 | 0.612422 | 0.006369024 | 0.002876209 | 0.009859281 | unavailable |

**4. Verdict.** **Description.** Compare the saved full forecast to a refitted reduced model. Retune 200 sign controls per split on the omitted block only.

**5. Limit.** Exploratory. Fixed-forecast 95% intervals resample prompt groups 2,000 times. Correlated cues can substitute for each other. No causal or welfare claim. No ledger row. Earlier exposures and missing evidence remain in force.

**6. Withholding and release.** Individual records, texts, identities and fitted personal weights stay with the source. All available group statistics are reportable under DC.

**7. Tables and code.** [TP228-layout.json](../../../docs/exchange/r42/dec19c/block-197/results/TP228-layout.json) · [TOMPATHY_0.3_ENGINE_CAMPAIGN_PACKET_2026-12-19.md](../../../TOMPATHY_0.3_ENGINE_CAMPAIGN_PACKET_2026-12-19.md) · [w39_dec19c_omission.py](../../../scripts/w39_dec19c_omission.py) · [spark_cpu-plan.json](../../../docs/exchange/r42/dec19c/block-197/spark_cpu-plan.json) · [REGISTRATION.md](../../../docs/exchange/r42/dec19c/REGISTRATION.md) · [RESERVE.md](../../../docs/exchange/r42/dec19c/RESERVE.md) · [Report builder](../../../scripts/r48_reports.py)
