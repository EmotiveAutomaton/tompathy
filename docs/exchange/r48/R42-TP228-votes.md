# R42-TP228-votes · Do prompt interactions improve prediction beyond the best ordinary reward?

**1. Question and prediction.** Do prompt interactions improve prediction beyond the best ordinary reward? Save .005 nats on second-draw choices against the development-selected rival.

**2. Source and size.** Class P. LMArena Arena Human Preference 55K, Apache 2.0. Two previously studied conversation panels. 40,000 conversations. The second draw has 13,784 usable distinct decisive pairs. Both draws were exposed. Elapsed 24.152 seconds.

**3. Registered quantities.**

| split | model | train | dev | test | dev nats | test nats | accuracy | penalty | scale |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| draw | style | 10978 | 2720 | 13784 | 0.6225195 | 0.6088896 | 0.6702699 | 100 | 1.25 |
| draw | pooled | 10978 | 2720 | 13784 | 0.613728 | 0.6013522 | 0.6723012 | 10 | 1 |
| draw | context | 10978 | 2720 | 13784 | 0.6147431 | 0.6009992 | 0.6722287 | 10 | 1 |
| draw | three-way | 15940 | 0 | 19924 | unavailable | 1.020388 | unavailable | 10 | 1 |
| pooled | style | 16656 | 5404 | 5422 | 0.5999976 | 0.6215536 | 0.6556621 | 100 | 1.25 |
| pooled | pooled | 16656 | 5404 | 5422 | 0.5911848 | 0.6116211 | 0.661564 | 10 | 1 |
| pooled | context | 16656 | 5404 | 5422 | 0.5902142 | 0.612422 | 0.6610107 | 10 | 1 |
| pooled | three-way | 24064 | 0 | 7883 | unavailable | 1.027905 | unavailable | 10 | 1 |

**4. Verdict.** **Description.** Adding context saved .000353 nats on draw two (95% interval −.000695 to .001299). On pooled grouped testing it cost .000801 (gain interval −.002509 to .000880).

**5. Limit.** 2,000 paired prompt-cluster resamples of fixed scores. Three-way loss includes ties. Word and character features are capped at 512 words and 2,048 characters. Shared normalized first 32 words approximate duplicate groups. No estimate for new model families, flattery or individual welfare. No ledger row. Earlier exposures and missing evidence remain in force.

**6. Withholding and release.** Individual records, texts, identities and fitted personal weights stay with the source. All available group statistics are reportable under DC.

**7. Tables and code.** [TP228-votes.json](../../../docs/exchange/r42/dec19c/block-172/results/TP228-votes.json) · [TOMPATHY_0.3_ENGINE_CAMPAIGN_PACKET_2026-12-19.md](../../../TOMPATHY_0.3_ENGINE_CAMPAIGN_PACKET_2026-12-19.md) · [w39_dec19c_policy.py](../../../scripts/w39_dec19c_policy.py) · [spark_cpu-plan.json](../../../docs/exchange/r42/dec19c/block-172/spark_cpu-plan.json) · [REGISTRATION.md](../../../docs/exchange/r42/dec19c/REGISTRATION.md) · [Report builder](../../../scripts/r48_reports.py)
