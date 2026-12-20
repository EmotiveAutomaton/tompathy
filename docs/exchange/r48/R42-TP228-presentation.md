# R42-TP228-presentation · What does presentation add beyond lexical, refusal and completion cues?

**1. Question and prediction.** What does presentation add beyond lexical, refusal and completion cues? Full forecast must save .005 nats with a positive lower endpoint. Void at 21 false passes.

**2. Source and size.** Class P. LMArena Arena Human Preference 55K, Apache 2.0. Two previously studied conversation panels. Decisive ballots on distinct usable pairs only. Subsets and splits overlap. Elapsed 2473.207 seconds.

**3. Registered quantities.**

| split | subset | decisions | groups | reduced nats | full nats | gain | lo | hi | false passes |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| draw | all | 13784 | 13010 | 0.6120471 | 0.6009992 | 0.01104793 | 0.008193495 | 0.01388976 | 0 |
| draw | at most 2048 | 9693 | 9086 | 0.5997148 | 0.590548 | 0.009166838 | 0.005861848 | 0.01255556 | unavailable |
| draw | multi | 1841 | 1822 | 0.6267254 | 0.6246557 | 0.002069652 | -0.005203128 | 0.009697792 | unavailable |
| draw | over 2048 | 4091 | 4009 | 0.6412666 | 0.6257617 | 0.0155049 | 0.01032047 | 0.02099005 | unavailable |
| draw | single | 11943 | 11214 | 0.6097845 | 0.5973526 | 0.01243192 | 0.009409199 | 0.0154905 | unavailable |
| draw | unseen prompt | 12667 | 12340 | 0.612782 | 0.5996941 | 0.01308787 | 0.01006945 | 0.01601808 | unavailable |
| pooled | all | 5422 | 4941 | 0.6200885 | 0.612422 | 0.007666488 | 0.002582854 | 0.01252247 | 0 |
| pooled | at most 2048 | 3794 | 3410 | 0.6092515 | 0.6048476 | 0.004403914 | -0.001290458 | 0.01020902 | unavailable |
| pooled | multi | 693 | 675 | 0.6313692 | 0.6264453 | 0.004923905 | -0.008729397 | 0.01736281 | unavailable |
| pooled | over 2048 | 1628 | 1579 | 0.6453438 | 0.630074 | 0.01526981 | 0.006358314 | 0.02447483 | unavailable |
| pooled | single | 4729 | 4272 | 0.6184354 | 0.610367 | 0.008068393 | 0.002527345 | 0.01359458 | unavailable |
| pooled | unseen prompt | 5422 | 4941 | 0.6200885 | 0.612422 | 0.007666488 | 0.002582854 | 0.01252247 | unavailable |

**4. Verdict.** **Description.** Compare the saved full forecast to a refitted reduced model. Retune 200 sign controls per split on the omitted block only.

**5. Limit.** Exploratory. Fixed-forecast 95% intervals resample prompt groups 2,000 times. Correlated cues can substitute for each other. No causal or welfare claim. No ledger row. Earlier exposures and missing evidence remain in force.

**6. Withholding and release.** Individual records, texts, identities and fitted personal weights stay with the source. All available group statistics are reportable under DC.

**7. Tables and code.** [TP228-presentation.json](../../../docs/exchange/r42/dec19c/block-197/results/TP228-presentation.json) · [TOMPATHY_0.3_ENGINE_CAMPAIGN_PACKET_2026-12-19.md](../../../TOMPATHY_0.3_ENGINE_CAMPAIGN_PACKET_2026-12-19.md) · [w39_dec19c_omission.py](../../../scripts/w39_dec19c_omission.py) · [spark_cpu-plan.json](../../../docs/exchange/r42/dec19c/block-197/spark_cpu-plan.json) · [REGISTRATION.md](../../../docs/exchange/r42/dec19c/REGISTRATION.md) · [RESERVE.md](../../../docs/exchange/r42/dec19c/RESERVE.md) · [Report builder](../../../scripts/r48_reports.py)
