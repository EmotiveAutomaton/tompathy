# R42-TP228-one-to-many · Do prompt interactions learned on single turns help on longer conversations?

**1. Question and prediction.** Do prompt interactions learned on single turns help on longer conversations? Save .005 nats with a positive lower endpoint. Void at 21 false passes.

**2. Source and size.** Class P. LMArena Arena Human Preference 55K, Apache 2.0. Two previously studied conversation panels. Decisive usable ballots only. Train and tune in one dialogue-length group. Score entirely in the other. Elapsed 1698.660 seconds.

**3. Registered quantities.**

| split | subset | ballots | groups | rival nats | expanded nats | gain | lo | hi | false passes |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| draw | all | 1841 | 1822 | 0.6269841 | 0.6294101 | -0.002426011 | -0.005370133 | 0.0006480861 | 0 |
| draw | at most 2048 | 580 | 571 | 0.5985809 | 0.5990387 | -0.0004577464 | -0.005631964 | 0.004100178 | unavailable |
| draw | multi | 1841 | 1822 | 0.6269841 | 0.6294101 | -0.002426011 | -0.005370133 | 0.0006480861 | unavailable |
| draw | over 2048 | 1261 | 1255 | 0.6400482 | 0.6433795 | -0.003331319 | -0.007259194 | 0.0004302618 | unavailable |
| draw | unseen prompt | 1808 | 1799 | 0.6255732 | 0.6280212 | -0.002447983 | -0.005326276 | 0.0005982393 | unavailable |
| pooled | all | 693 | 675 | 0.6292854 | 0.6310616 | -0.001776225 | -0.008484011 | 0.004171438 | 0 |
| pooled | at most 2048 | 209 | 205 | 0.6166939 | 0.6235067 | -0.006812821 | -0.01881295 | 0.003403403 | unavailable |
| pooled | multi | 693 | 675 | 0.6292854 | 0.6310616 | -0.001776225 | -0.008484011 | 0.004171438 | unavailable |
| pooled | over 2048 | 484 | 474 | 0.6347226 | 0.634324 | 0.0003986683 | -0.007163755 | 0.00783286 | unavailable |
| pooled | unseen prompt | 693 | 675 | 0.6292854 | 0.6310616 | -0.001776225 | -0.008484011 | 0.004171438 | unavailable |

**4. Verdict.** **Description.** Compare pooled features to the same features plus prompt interactions and overlap with 200 whole-prompt sign controls.

**5. Limit.** Previously studied panels overlap. A dialogue contributes one ballot. Changes in topic and model mix could also affect transfer. No ledger row. Earlier exposures and missing evidence remain in force.

**6. Withholding and release.** Individual records, texts, identities and fitted personal weights stay with the source. All available group statistics are reportable under DC.

**7. Tables and code.** [TP228-one-to-many.json](../../../docs/exchange/r42/dec19c/block-204/results/TP228-one-to-many.json) · [TOMPATHY_0.3_ENGINE_CAMPAIGN_PACKET_2026-12-19.md](../../../TOMPATHY_0.3_ENGINE_CAMPAIGN_PACKET_2026-12-19.md) · [w39_dec19c_ties.py](../../../scripts/w39_dec19c_ties.py) · [spark_cpu-plan.json](../../../docs/exchange/r42/dec19c/block-204/spark_cpu-plan.json) · [REGISTRATION.md](../../../docs/exchange/r42/dec19c/REGISTRATION.md) · [TIES.md](../../../docs/exchange/r42/dec19c/TIES.md) · [Report builder](../../../scripts/r48_reports.py)
