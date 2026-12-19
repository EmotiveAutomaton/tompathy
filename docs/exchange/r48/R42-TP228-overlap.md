# R42-TP228-overlap · Do shared prompt words improve the vote forecast?

**1. Question and prediction.** Do shared prompt words improve the vote forecast? Require .005 nats and a positive lower endpoint. Withhold at 21 false passes.

**2. Source and size.** Class P. LMArena Arena Human Preference 55K, Apache 2.0. Two previously studied conversation panels. Decision counts exclude ties and identical or unusable answers. Split and subgroup rows overlap. Elapsed 2027.433 seconds.

**3. Registered quantities.**

| split | subset | rival | decisions | groups | rival nats | added nats | gain | lo | hi | false passes |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| draw | all | pooled | 13784 | 13010 | 0.6013522 | 0.6012572 | 9.502605e-05 | -0.0002993659 | 0.0005028421 | 0 |
| draw | at most 2048 | pooled | 9693 | 9086 | 0.59135 | 0.591152 | 0.0001979582 | -0.0002981212 | 0.0007372387 | unavailable |
| draw | multi | pooled | 1841 | 1822 | 0.6240347 | 0.6242213 | -0.0001866397 | -0.001146042 | 0.0007016544 | unavailable |
| draw | over 2048 | pooled | 4091 | 4009 | 0.6250511 | 0.6252 | -0.000148856 | -0.0007633892 | 0.0004537786 | unavailable |
| draw | single | pooled | 11943 | 11214 | 0.5978558 | 0.5977173 | 0.0001384445 | -0.0003138645 | 0.0005755511 | unavailable |
| draw | unseen prompt | pooled | 12667 | 12340 | 0.5998738 | 0.6000456 | -0.0001718762 | -0.0005851929 | 0.0002389508 | unavailable |
| pooled | all | pooled | 5422 | 4941 | 0.6116211 | 0.6119332 | -0.0003121565 | -0.001016777 | 0.000440724 | 0 |
| pooled | at most 2048 | pooled | 3794 | 3410 | 0.6042487 | 0.6042895 | -4.085146e-05 | -0.000950362 | 0.0009383847 | unavailable |
| pooled | multi | pooled | 693 | 675 | 0.6265217 | 0.6276722 | -0.001150544 | -0.002909958 | 0.0005887366 | unavailable |
| pooled | over 2048 | pooled | 1628 | 1579 | 0.6288022 | 0.6297467 | -0.0009444239 | -0.002033985 | 0.0001020608 | unavailable |
| pooled | single | pooled | 4729 | 4272 | 0.6094375 | 0.6096268 | -0.0001892971 | -0.00101064 | 0.0006420029 | unavailable |
| pooled | unseen prompt | pooled | 5422 | 4941 | 0.6116211 | 0.6119332 | -0.0003121565 | -0.001016777 | 0.000440724 | unavailable |

**4. Verdict.** **Description.** Ablation against the development-selected rival. The two split summaries each have 200 refitted prompt-group sign controls.

**5. Limit.** Exploratory. Two thousand resamples of prompt groups on fixed predictions. Feature orientation is a falsification check. A ballot need not reflect the questioner's aims. No ledger row. Earlier exposures and missing evidence remain in force.

**6. Withholding and release.** Individual records, texts, identities and fitted personal weights stay with the source. All available group statistics are reportable under DC.

**7. Tables and code.** [TP228-overlap.json](../../../docs/exchange/r42/dec19c/block-189/results/TP228-overlap.json) · [TOMPATHY_0.3_ENGINE_CAMPAIGN_PACKET_2026-12-19.md](../../../TOMPATHY_0.3_ENGINE_CAMPAIGN_PACKET_2026-12-19.md) · [w39_dec19c_ablation.py](../../../scripts/w39_dec19c_ablation.py) · [spark_cpu-plan.json](../../../docs/exchange/r42/dec19c/block-189/spark_cpu-plan.json) · [REGISTRATION.md](../../../docs/exchange/r42/dec19c/REGISTRATION.md) · [RIVALS.md](../../../docs/exchange/r42/dec19c/RIVALS.md) · [Report builder](../../../scripts/r48_reports.py)
