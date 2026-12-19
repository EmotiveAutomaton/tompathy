# R42-TP228-interaction · Do prompt and style interactions improve the vote forecast?

**1. Question and prediction.** Do prompt and style interactions improve the vote forecast? Require .005 nats and a positive lower endpoint. Withhold at 21 false passes.

**2. Source and size.** Class P. LMArena Arena Human Preference 55K, Apache 2.0. Two previously studied conversation panels. Decision counts exclude ties and identical or unusable answers. Split and subgroup rows overlap. Elapsed 2150.277 seconds.

**3. Registered quantities.**

| split | subset | rival | decisions | groups | rival nats | added nats | gain | lo | hi | false passes |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| draw | all | pooled | 13784 | 13010 | 0.6013522 | 0.6010354 | 0.0003168099 | -0.0006324623 | 0.00115878 | 0 |
| draw | at most 2048 | pooled | 9693 | 9086 | 0.59135 | 0.5906784 | 0.0006715813 | -0.0003143049 | 0.001692533 | unavailable |
| draw | multi | pooled | 1841 | 1822 | 0.6240347 | 0.6243728 | -0.0003381472 | -0.003032789 | 0.002440303 | unavailable |
| draw | over 2048 | pooled | 4091 | 4009 | 0.6250511 | 0.6255749 | -0.0005237668 | -0.002373571 | 0.001344626 | unavailable |
| draw | single | pooled | 11943 | 11214 | 0.5978558 | 0.597438 | 0.0004177708 | -0.0005332255 | 0.001355897 | unavailable |
| draw | unseen prompt | pooled | 12667 | 12340 | 0.5998738 | 0.5994946 | 0.000379198 | -0.0004979592 | 0.001238153 | unavailable |
| pooled | all | pooled | 5422 | 4941 | 0.6116211 | 0.6120778 | -0.0004566691 | -0.002073881 | 0.001159123 | 0 |
| pooled | at most 2048 | pooled | 3794 | 3410 | 0.6042487 | 0.6047549 | -0.0005061988 | -0.002297205 | 0.001256446 | unavailable |
| pooled | multi | pooled | 693 | 675 | 0.6265217 | 0.6253789 | 0.001142834 | -0.003663944 | 0.00553106 | unavailable |
| pooled | over 2048 | pooled | 1628 | 1579 | 0.6288022 | 0.6291435 | -0.0003412418 | -0.00332955 | 0.002516252 | unavailable |
| pooled | single | pooled | 4729 | 4272 | 0.6094375 | 0.6101286 | -0.0006910645 | -0.002308426 | 0.0007584079 | unavailable |
| pooled | unseen prompt | pooled | 5422 | 4941 | 0.6116211 | 0.6120778 | -0.0004566691 | -0.002073881 | 0.001159123 | unavailable |

**4. Verdict.** **Description.** Ablation against the development-selected rival. The two split summaries each have 200 refitted prompt-group sign controls.

**5. Limit.** Exploratory. Two thousand resamples of prompt groups on fixed predictions. Feature orientation is a falsification check. A ballot need not reflect the questioner's aims. No ledger row. Earlier exposures and missing evidence remain in force.

**6. Withholding and release.** Individual records, texts, identities and fitted personal weights stay with the source. All available group statistics are reportable under DC.

**7. Tables and code.** [TP228-interaction.json](../../../docs/exchange/r42/dec19c/block-193/results/TP228-interaction.json) · [TOMPATHY_0.3_ENGINE_CAMPAIGN_PACKET_2026-12-19.md](../../../TOMPATHY_0.3_ENGINE_CAMPAIGN_PACKET_2026-12-19.md) · [w39_dec19c_ablation.py](../../../scripts/w39_dec19c_ablation.py) · [spark_cpu-plan.json](../../../docs/exchange/r42/dec19c/block-193/spark_cpu-plan.json) · [REGISTRATION.md](../../../docs/exchange/r42/dec19c/REGISTRATION.md) · [RIVALS.md](../../../docs/exchange/r42/dec19c/RIVALS.md) · [Report builder](../../../scripts/r48_reports.py)
