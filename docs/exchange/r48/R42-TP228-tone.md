# R42-TP228-tone · Do punctuation and refusal prefixes add information beyond text?

**1. Question and prediction.** Do punctuation and refusal prefixes add information beyond text? Full forecast must save .005 nats with a positive lower endpoint. Void at 21 false passes.

**2. Source and size.** Class P. LMArena Arena Human Preference 55K, Apache 2.0. Two previously studied conversation panels. Decisive ballots on distinct usable pairs only. Subsets and splits overlap. Elapsed 2494.799 seconds.

**3. Registered quantities.**

| split | subset | decisions | groups | reduced nats | full nats | gain | lo | hi | false passes |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| draw | all | 13784 | 13010 | 0.601505 | 0.6009992 | 0.0005058015 | 2.682551e-05 | 0.001020765 | 0 |
| draw | at most 2048 | 9693 | 9086 | 0.5910735 | 0.590548 | 0.0005255158 | 5.920324e-06 | 0.001040393 | unavailable |
| draw | multi | 1841 | 1822 | 0.6250595 | 0.6246557 | 0.0004037869 | -0.00184984 | 0.002650323 | unavailable |
| draw | over 2048 | 4091 | 4009 | 0.6262208 | 0.6257617 | 0.0004590914 | -0.0007308219 | 0.001634612 | unavailable |
| draw | single | 11943 | 11214 | 0.5978741 | 0.5973526 | 0.0005215269 | 4.042241e-05 | 0.0009753167 | unavailable |
| draw | unseen prompt | 12667 | 12340 | 0.6002098 | 0.5996941 | 0.0005157195 | -6.654766e-06 | 0.001030939 | unavailable |
| pooled | all | 5422 | 4941 | 0.6124137 | 0.612422 | -8.333406e-06 | -0.001011399 | 0.001013237 | 0 |
| pooled | at most 2048 | 3794 | 3410 | 0.6047126 | 0.6048476 | -0.0001349773 | -0.001198916 | 0.0009271885 | unavailable |
| pooled | multi | 693 | 675 | 0.6274989 | 0.6264453 | 0.001053525 | -0.00383284 | 0.005718267 | unavailable |
| pooled | over 2048 | 1628 | 1579 | 0.6303608 | 0.630074 | 0.0002868059 | -0.002039924 | 0.002633282 | unavailable |
| pooled | single | 4729 | 4272 | 0.6102031 | 0.610367 | -0.0001639409 | -0.001103572 | 0.0007842023 | unavailable |
| pooled | unseen prompt | 5422 | 4941 | 0.6124137 | 0.612422 | -8.333406e-06 | -0.001011399 | 0.001013237 | unavailable |

**4. Verdict.** **Description.** Compare the saved full forecast to a refitted reduced model. Retune 200 sign controls per split on the omitted block only.

**5. Limit.** Exploratory. Fixed-forecast 95% intervals resample prompt groups 2,000 times. Correlated cues can substitute for each other. No causal or welfare claim. No ledger row. Earlier exposures and missing evidence remain in force.

**6. Withholding and release.** Individual records, texts, identities and fitted personal weights stay with the source. All available group statistics are reportable under DC.

**7. Tables and code.** [TP228-tone.json](../../../docs/exchange/r42/dec19c/block-197/results/TP228-tone.json) · [TOMPATHY_0.3_ENGINE_CAMPAIGN_PACKET_2026-12-19.md](../../../TOMPATHY_0.3_ENGINE_CAMPAIGN_PACKET_2026-12-19.md) · [w39_dec19c_omission.py](../../../scripts/w39_dec19c_omission.py) · [spark_cpu-plan.json](../../../docs/exchange/r42/dec19c/block-197/spark_cpu-plan.json) · [REGISTRATION.md](../../../docs/exchange/r42/dec19c/REGISTRATION.md) · [RESERVE.md](../../../docs/exchange/r42/dec19c/RESERVE.md) · [Report builder](../../../scripts/r48_reports.py)
