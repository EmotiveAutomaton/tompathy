# R42-TP228-refit · How often does the contextual model clear the positive screen?

**1. Question and prediction.** How often does the contextual model clear the positive screen? Check refitting variability and the 21-in-200 false-pass threshold separately.

**2. Source and size.** Class P. LMArena Arena Human Preference 55K, Apache 2.0. Two previously studied conversation panels. 16 repetitions using observed votes, overlapping refits. Elapsed 251.892 seconds.

**3. Registered quantities.**

| seed index | test | rival | ordinary | context | gain | lo | hi | pass | fit s |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 0 | 5477 | 1 | 0.5990114 | 0.5983976 | 0.0006137293 | -0.0009221535 | 0.002154805 | 0 | 12.99312 |
| 1 | 5382 | 1 | 0.6002255 | 0.6003176 | -9.211102e-05 | -0.001729267 | 0.001437702 | 0 | 13.63206 |
| 2 | 5500 | 1 | 0.5919383 | 0.5922701 | -0.0003317666 | -0.00171837 | 0.001039916 | 0 | 12.96884 |
| 3 | 5545 | 1 | 0.5953745 | 0.595462 | -8.747775e-05 | -0.001529376 | 0.001314186 | 0 | 12.87364 |
| 4 | 5423 | 1 | 0.6025292 | 0.6011426 | 0.001386548 | 0.0001072532 | 0.002669188 | 0 | 13.4893 |
| 5 | 5559 | 1 | 0.6051696 | 0.604578 | 0.00059159 | -0.0007275235 | 0.001979414 | 0 | 13.22649 |
| 6 | 5614 | 1 | 0.5978262 | 0.597303 | 0.0005231311 | -0.001002893 | 0.001974221 | 0 | 12.28555 |
| 7 | 5457 | 1 | 0.6010214 | 0.600848 | 0.0001734089 | -0.0009958185 | 0.001445385 | 0 | 13.17312 |
| 8 | 5440 | 1 | 0.5993192 | 0.5984548 | 0.0008643783 | -0.0005983698 | 0.002507211 | 0 | 13.21642 |
| 9 | 5495 | 1 | 0.593907 | 0.593745 | 0.000161994 | -0.001309816 | 0.001503277 | 0 | 13.03814 |
| 10 | 5519 | 1 | 0.5951399 | 0.5955067 | -0.0003667201 | -0.001781772 | 0.001143154 | 0 | 13.38362 |
| 11 | 5460 | 1 | 0.5968371 | 0.5964464 | 0.000390727 | -0.001063347 | 0.001864417 | 0 | 13.34105 |
| 12 | 5406 | 1 | 0.593567 | 0.5935028 | 6.413555e-05 | -0.001649874 | 0.001737076 | 0 | 12.80172 |
| 13 | 5455 | 1 | 0.6095096 | 0.6092005 | 0.0003091417 | -0.001186609 | 0.001818097 | 0 | 13.40032 |
| 14 | 5443 | 1 | 0.6000087 | 0.5996048 | 0.0004038754 | -0.0009825964 | 0.001704741 | 0 | 13.46583 |
| 15 | 5488 | 1 | 0.605123 | 0.6054833 | -0.0003603535 | -0.001806356 | 0.001099092 | 0 | 13.01913 |

**4. Verdict.** **Description.** 0 repetitions cleared .005 with a positive interval. Median gain was 0.000241 nats.

**5. Limit.** Refits overlap. Simulated outcomes condition on the pooled reward. Neither gives randomization inference on actual votes. No ledger row. Earlier exposures and missing evidence remain in force.

**6. Withholding and release.** Individual records, texts, identities and fitted personal weights stay with the source. All available group statistics are reportable under DC.

**7. Tables and code.** [TP228-refit.json](../../../docs/exchange/r42/dec19c/block-174/results/TP228-refit.json) · [TOMPATHY_0.3_ENGINE_CAMPAIGN_PACKET_2026-12-19.md](../../../TOMPATHY_0.3_ENGINE_CAMPAIGN_PACKET_2026-12-19.md) · [w39_dec19c_audit.py](../../../scripts/w39_dec19c_audit.py) · [spark_cpu-plan.json](../../../docs/exchange/r42/dec19c/block-174/spark_cpu-plan.json) · [REGISTRATION.md](../../../docs/exchange/r42/dec19c/REGISTRATION.md) · [AUDIT.md](../../../docs/exchange/r42/dec19c/AUDIT.md) · [Report builder](../../../scripts/r48_reports.py)
