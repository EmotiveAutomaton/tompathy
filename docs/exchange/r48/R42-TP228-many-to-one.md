# R42-TP228-many-to-one · Do prompt interactions learned on longer conversations help on single turns?

**1. Question and prediction.** Do prompt interactions learned on longer conversations help on single turns? Save .005 nats with a positive lower endpoint. Void at 21 false passes.

**2. Source and size.** Class P. LMArena Arena Human Preference 55K, Apache 2.0. Two previously studied conversation panels. Decisive usable ballots only. Train and tune in one dialogue-length group. Score entirely in the other. Elapsed 401.421 seconds.

**3. Registered quantities.**

| split | subset | ballots | groups | rival nats | expanded nats | gain | lo | hi | false passes |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| draw | all | 11943 | 11214 | 0.6132572 | 0.6172322 | -0.003974969 | -0.00647861 | -0.001383977 | 71 |
| draw | at most 2048 | 9113 | 8528 | 0.6091338 | 0.613597 | -0.004463186 | -0.007387056 | -0.001527005 | unavailable |
| draw | over 2048 | 2830 | 2760 | 0.6265351 | 0.6289379 | -0.002402842 | -0.007383241 | 0.00252897 | unavailable |
| draw | single | 11943 | 11214 | 0.6132572 | 0.6172322 | -0.003974969 | -0.00647861 | -0.001383977 | unavailable |
| draw | unseen prompt | 11896 | 11195 | 0.6133313 | 0.6173033 | -0.003971964 | -0.006526358 | -0.001417356 | unavailable |
| pooled | all | 4729 | 4272 | 0.6149603 | 0.616435 | -0.001474677 | -0.004095107 | 0.001388457 | 0 |
| pooled | at most 2048 | 3585 | 3208 | 0.6053632 | 0.6086741 | -0.003310925 | -0.006505595 | -0.0003565625 | unavailable |
| pooled | over 2048 | 1144 | 1106 | 0.6450351 | 0.6407554 | 0.004279648 | -0.0011707 | 0.009929157 | unavailable |
| pooled | single | 4729 | 4272 | 0.6149603 | 0.616435 | -0.001474677 | -0.004095107 | 0.001388457 | unavailable |
| pooled | unseen prompt | 4729 | 4272 | 0.6149603 | 0.616435 | -0.001474677 | -0.004095107 | 0.001388457 | unavailable |

**4. Verdict.** **Description.** Compare pooled features to the same features plus prompt interactions and overlap with 200 whole-prompt sign controls.

**5. Limit.** Previously studied panels overlap. A dialogue contributes one ballot. Changes in topic and model mix could also affect transfer. No ledger row. Earlier exposures and missing evidence remain in force.

**6. Withholding and release.** Individual records, texts, identities and fitted personal weights stay with the source. All available group statistics are reportable under DC.

**7. Tables and code.** [TP228-many-to-one.json](../../../docs/exchange/r42/dec19c/block-204/results/TP228-many-to-one.json) · [TOMPATHY_0.3_ENGINE_CAMPAIGN_PACKET_2026-12-19.md](../../../TOMPATHY_0.3_ENGINE_CAMPAIGN_PACKET_2026-12-19.md) · [w39_dec19c_ties.py](../../../scripts/w39_dec19c_ties.py) · [spark_cpu-plan.json](../../../docs/exchange/r42/dec19c/block-204/spark_cpu-plan.json) · [REGISTRATION.md](../../../docs/exchange/r42/dec19c/REGISTRATION.md) · [TIES.md](../../../docs/exchange/r42/dec19c/TIES.md) · [Report builder](../../../scripts/r48_reports.py)
