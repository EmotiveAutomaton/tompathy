# R42-TP228-diction · Can style and prompt interactions recover the full text forecast?

**1. Question and prediction.** Can style and prompt interactions recover the full text forecast? Full forecast must save .005 nats with a positive lower endpoint. Void at 21 false passes.

**2. Source and size.** Class P. LMArena Arena Human Preference 55K, Apache 2.0. Two previously studied conversation panels. Decisive ballots on distinct usable pairs only. Subsets and splits overlap. Elapsed 2570.387 seconds.

**3. Registered quantities.**

| split | subset | decisions | groups | reduced nats | full nats | gain | lo | hi | false passes |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| draw | all | 13784 | 13010 | 0.611259 | 0.6009992 | 0.01025984 | 0.007976909 | 0.01239128 | 0 |
| draw | at most 2048 | 9693 | 9086 | 0.603466 | 0.590548 | 0.01291801 | 0.01020347 | 0.01560345 | unavailable |
| draw | multi | 1841 | 1822 | 0.6328095 | 0.6246557 | 0.008153776 | 0.00273993 | 0.01360145 | unavailable |
| draw | over 2048 | 4091 | 4009 | 0.6297234 | 0.6257617 | 0.003961705 | 0.0002514102 | 0.007529925 | unavailable |
| draw | single | 11943 | 11214 | 0.607937 | 0.5973526 | 0.01058448 | 0.008144924 | 0.01299661 | unavailable |
| draw | unseen prompt | 12667 | 12340 | 0.6096365 | 0.5996941 | 0.009942415 | 0.007695891 | 0.01201042 | unavailable |
| pooled | all | 5422 | 4941 | 0.6211573 | 0.612422 | 0.008735227 | 0.005805802 | 0.01176075 | 0 |
| pooled | at most 2048 | 3794 | 3410 | 0.6130957 | 0.6048476 | 0.008248125 | 0.004661984 | 0.01208091 | unavailable |
| pooled | multi | 693 | 675 | 0.6395298 | 0.6264453 | 0.01308444 | 0.004894178 | 0.02149168 | unavailable |
| pooled | over 2048 | 1628 | 1579 | 0.6399444 | 0.630074 | 0.009870402 | 0.005670761 | 0.01412294 | unavailable |
| pooled | single | 4729 | 4272 | 0.6184649 | 0.610367 | 0.008097883 | 0.004832153 | 0.01141196 | unavailable |
| pooled | unseen prompt | 5422 | 4941 | 0.6211573 | 0.612422 | 0.008735227 | 0.005805802 | 0.01176075 | unavailable |

**4. Verdict.** **Description.** Compare the saved full forecast to a refitted reduced model. Retune 200 sign controls per split on the omitted block only.

**5. Limit.** Exploratory. Fixed-forecast 95% intervals resample prompt groups 2,000 times. Correlated cues can substitute for each other. No causal or welfare claim. No ledger row. Earlier exposures and missing evidence remain in force.

**6. Withholding and release.** Individual records, texts, identities and fitted personal weights stay with the source. All available group statistics are reportable under DC.

**7. Tables and code.** [TP228-diction.json](../../../docs/exchange/r42/dec19c/block-197/results/TP228-diction.json) · [TOMPATHY_0.3_ENGINE_CAMPAIGN_PACKET_2026-12-19.md](../../../TOMPATHY_0.3_ENGINE_CAMPAIGN_PACKET_2026-12-19.md) · [w39_dec19c_omission.py](../../../scripts/w39_dec19c_omission.py) · [spark_cpu-plan.json](../../../docs/exchange/r42/dec19c/block-197/spark_cpu-plan.json) · [REGISTRATION.md](../../../docs/exchange/r42/dec19c/REGISTRATION.md) · [RESERVE.md](../../../docs/exchange/r42/dec19c/RESERVE.md) · [Report builder](../../../scripts/r48_reports.py)
