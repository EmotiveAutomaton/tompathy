# R42-TP228-words · What do words and their prompt overlap add beyond character trigrams?

**1. Question and prediction.** What do words and their prompt overlap add beyond character trigrams? Full forecast must save .005 nats with a positive lower endpoint. Void at 21 false passes.

**2. Source and size.** Class P. LMArena Arena Human Preference 55K, Apache 2.0. Two previously studied conversation panels. Decisive ballots on distinct usable pairs only. Subsets and splits overlap. Elapsed 2438.064 seconds.

**3. Registered quantities.**

| split | subset | decisions | groups | reduced nats | full nats | gain | lo | hi | false passes |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| draw | all | 13784 | 13010 | 0.6029495 | 0.6009992 | 0.001950339 | 0.00108381 | 0.002798078 | 0 |
| draw | at most 2048 | 9693 | 9086 | 0.5927004 | 0.590548 | 0.002152429 | 0.001081796 | 0.003273595 | unavailable |
| draw | multi | 1841 | 1822 | 0.6270263 | 0.6246557 | 0.002370618 | 0.0001893946 | 0.004567396 | unavailable |
| draw | over 2048 | 4091 | 4009 | 0.6272332 | 0.6257617 | 0.001471518 | 7.463075e-05 | 0.002808494 | unavailable |
| draw | single | 11943 | 11214 | 0.5992381 | 0.5973526 | 0.001885553 | 0.0008931818 | 0.002845646 | unavailable |
| draw | unseen prompt | 12667 | 12340 | 0.6011294 | 0.5996941 | 0.001435275 | 0.0005461009 | 0.002287468 | unavailable |
| pooled | all | 5422 | 4941 | 0.6137284 | 0.612422 | 0.001306397 | -0.0001477077 | 0.002869674 | 0 |
| pooled | at most 2048 | 3794 | 3410 | 0.605873 | 0.6048476 | 0.00102541 | -0.0008646358 | 0.003053456 | unavailable |
| pooled | multi | 693 | 675 | 0.6295379 | 0.6264453 | 0.003092551 | -0.0007006336 | 0.007042327 | unavailable |
| pooled | over 2048 | 1628 | 1579 | 0.6320352 | 0.630074 | 0.001961228 | -0.0002470097 | 0.004111323 | unavailable |
| pooled | single | 4729 | 4272 | 0.6114117 | 0.610367 | 0.00104465 | -0.0005528558 | 0.002712073 | unavailable |
| pooled | unseen prompt | 5422 | 4941 | 0.6137284 | 0.612422 | 0.001306397 | -0.0001477077 | 0.002869674 | unavailable |

**4. Verdict.** **Description.** Compare the saved full forecast to a refitted reduced model. Retune 200 sign controls per split on the omitted block only.

**5. Limit.** Exploratory. Fixed-forecast 95% intervals resample prompt groups 2,000 times. Correlated cues can substitute for each other. No causal or welfare claim. No ledger row. Earlier exposures and missing evidence remain in force.

**6. Withholding and release.** Individual records, texts, identities and fitted personal weights stay with the source. All available group statistics are reportable under DC.

**7. Tables and code.** [TP228-words.json](../../../docs/exchange/r42/dec19c/block-197/results/TP228-words.json) · [TOMPATHY_0.3_ENGINE_CAMPAIGN_PACKET_2026-12-19.md](../../../TOMPATHY_0.3_ENGINE_CAMPAIGN_PACKET_2026-12-19.md) · [w39_dec19c_omission.py](../../../scripts/w39_dec19c_omission.py) · [spark_cpu-plan.json](../../../docs/exchange/r42/dec19c/block-197/spark_cpu-plan.json) · [REGISTRATION.md](../../../docs/exchange/r42/dec19c/REGISTRATION.md) · [RESERVE.md](../../../docs/exchange/r42/dec19c/RESERVE.md) · [Report builder](../../../scripts/r48_reports.py)
