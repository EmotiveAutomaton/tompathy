# R42-TP228-completion · Does the finished mark add information beyond text and style?

**1. Question and prediction.** Does the finished mark add information beyond text and style? Full forecast must save .005 nats with a positive lower endpoint. Void at 21 false passes.

**2. Source and size.** Class P. LMArena Arena Human Preference 55K, Apache 2.0. Two previously studied conversation panels. Decisive ballots on distinct usable pairs only. Subsets and splits overlap. Elapsed 2546.704 seconds.

**3. Registered quantities.**

| split | subset | decisions | groups | reduced nats | full nats | gain | lo | hi | false passes |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| draw | all | 13784 | 13010 | 0.6355379 | 0.6009992 | 0.03453872 | 0.03042526 | 0.0388644 | 0 |
| draw | at most 2048 | 9693 | 9086 | 0.6407224 | 0.590548 | 0.05017436 | 0.04489803 | 0.05516845 | unavailable |
| draw | multi | 1841 | 1822 | 0.6499536 | 0.6246557 | 0.02529785 | 0.01372368 | 0.03681614 | unavailable |
| draw | over 2048 | 4091 | 4009 | 0.6232542 | 0.6257617 | -0.002507534 | -0.00998255 | 0.005221194 | unavailable |
| draw | single | 11943 | 11214 | 0.6333158 | 0.5973526 | 0.03596319 | 0.0308001 | 0.04070164 | unavailable |
| draw | unseen prompt | 12667 | 12340 | 0.6315787 | 0.5996941 | 0.03188457 | 0.02734455 | 0.03622859 | unavailable |
| pooled | all | 5422 | 4941 | 0.6439482 | 0.612422 | 0.03152614 | 0.02389609 | 0.03852795 | 0 |
| pooled | at most 2048 | 3794 | 3410 | 0.650806 | 0.6048476 | 0.04595844 | 0.03758406 | 0.05430527 | unavailable |
| pooled | multi | 693 | 675 | 0.6457297 | 0.6264453 | 0.01928439 | 0.001129291 | 0.03619674 | unavailable |
| pooled | over 2048 | 1628 | 1579 | 0.6279661 | 0.630074 | -0.002107852 | -0.0140019 | 0.01010292 | unavailable |
| pooled | single | 4729 | 4272 | 0.6436871 | 0.610367 | 0.03332008 | 0.02599981 | 0.04028372 | unavailable |
| pooled | unseen prompt | 5422 | 4941 | 0.6439482 | 0.612422 | 0.03152614 | 0.02389609 | 0.03852795 | unavailable |

**4. Verdict.** **Description.** Compare the saved full forecast to a refitted reduced model. Retune 200 sign controls per split on the omitted block only.

**5. Limit.** Exploratory. Fixed-forecast 95% intervals resample prompt groups 2,000 times. Correlated cues can substitute for each other. No causal or welfare claim. No ledger row. Earlier exposures and missing evidence remain in force.

**6. Withholding and release.** Individual records, texts, identities and fitted personal weights stay with the source. All available group statistics are reportable under DC.

**7. Tables and code.** [TP228-completion.json](../../../docs/exchange/r42/dec19c/block-197/results/TP228-completion.json) · [TOMPATHY_0.3_ENGINE_CAMPAIGN_PACKET_2026-12-19.md](../../../TOMPATHY_0.3_ENGINE_CAMPAIGN_PACKET_2026-12-19.md) · [w39_dec19c_omission.py](../../../scripts/w39_dec19c_omission.py) · [spark_cpu-plan.json](../../../docs/exchange/r42/dec19c/block-197/spark_cpu-plan.json) · [REGISTRATION.md](../../../docs/exchange/r42/dec19c/REGISTRATION.md) · [RESERVE.md](../../../docs/exchange/r42/dec19c/RESERVE.md) · [Report builder](../../../scripts/r48_reports.py)
