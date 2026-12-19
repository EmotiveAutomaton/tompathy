# R42-TP228-finish-free · Does context help without the finished mark?

**1. Question and prediction.** Does context help without the finished mark? Require .005 nats and a positive lower endpoint. Withhold at 21 false passes.

**2. Source and size.** Class P. LMArena Arena Human Preference 55K, Apache 2.0. Two previously studied conversation panels. Decision counts exclude ties and identical or unusable answers. Split and subgroup rows overlap. Elapsed 1849.458 seconds.

**3. Registered quantities.**

| split | subset | rival | decisions | groups | rival nats | added nats | gain | lo | hi | false passes |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| draw | all | pooled | 13784 | 13010 | 0.635123 | 0.6355379 | -0.000414962 | -0.00113386 | 0.000278748 | 0 |
| draw | at most 2048 | pooled | 9693 | 9086 | 0.6401823 | 0.6407224 | -0.0005400551 | -0.001376922 | 0.0003068114 | unavailable |
| draw | multi | pooled | 1841 | 1822 | 0.6494144 | 0.6499536 | -0.000539139 | -0.002456167 | 0.00135141 | unavailable |
| draw | over 2048 | pooled | 4091 | 4009 | 0.6231356 | 0.6232542 | -0.0001185731 | -0.001407199 | 0.001241 | unavailable |
| draw | single | pooled | 11943 | 11214 | 0.6329199 | 0.6333158 | -0.0003958203 | -0.001210877 | 0.0003228406 | unavailable |
| draw | unseen prompt | pooled | 12667 | 12340 | 0.6309394 | 0.6315787 | -0.0006392272 | -0.001360342 | 4.523898e-05 | unavailable |
| pooled | all | pooled | 5422 | 4941 | 0.6431838 | 0.6439482 | -0.0007643267 | -0.001997885 | 0.0005236127 | 0 |
| pooled | at most 2048 | pooled | 3794 | 3410 | 0.6500939 | 0.650806 | -0.0007121302 | -0.002157369 | 0.000736 | unavailable |
| pooled | multi | pooled | 693 | 675 | 0.645921 | 0.6457297 | 0.0001912669 | -0.002839689 | 0.00300059 | unavailable |
| pooled | over 2048 | pooled | 1628 | 1579 | 0.6270802 | 0.6279661 | -0.0008859688 | -0.003132366 | 0.001192131 | unavailable |
| pooled | single | pooled | 4729 | 4272 | 0.6427827 | 0.6436871 | -0.0009043619 | -0.002256341 | 0.0003760445 | unavailable |
| pooled | unseen prompt | pooled | 5422 | 4941 | 0.6431838 | 0.6439482 | -0.0007643267 | -0.001997885 | 0.0005236127 | unavailable |

**4. Verdict.** **Description.** Ablation against the development-selected rival. The two split summaries each have 200 refitted prompt-group sign controls.

**5. Limit.** Exploratory. Two thousand resamples of prompt groups on fixed predictions. Feature orientation is a falsification check. A ballot need not reflect the questioner's aims. No ledger row. Earlier exposures and missing evidence remain in force.

**6. Withholding and release.** Individual records, texts, identities and fitted personal weights stay with the source. All available group statistics are reportable under DC.

**7. Tables and code.** [TP228-finish-free.json](../../../docs/exchange/r42/dec19c/block-193/results/TP228-finish-free.json) · [TOMPATHY_0.3_ENGINE_CAMPAIGN_PACKET_2026-12-19.md](../../../TOMPATHY_0.3_ENGINE_CAMPAIGN_PACKET_2026-12-19.md) · [w39_dec19c_ablation.py](../../../scripts/w39_dec19c_ablation.py) · [spark_cpu-plan.json](../../../docs/exchange/r42/dec19c/block-193/spark_cpu-plan.json) · [REGISTRATION.md](../../../docs/exchange/r42/dec19c/REGISTRATION.md) · [RIVALS.md](../../../docs/exchange/r42/dec19c/RIVALS.md) · [Report builder](../../../scripts/r48_reports.py)
