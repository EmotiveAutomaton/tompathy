# R42-TP219-removal · Does earlier checking predict rework after removing a rule?

**1. Question and prediction.** Does earlier checking predict rework after removing a rule? Checking should fall when a penalty disappears.

**2. Source and size.** Class P. Generated fixtures only, weekend B registration. 194 held generated people with matched 12-step histories and paired interventions. Elapsed 0.121 seconds.

**3. Registered quantities.**

| outcome | model | people | rows | nats |
| --- | --- | --- | --- | --- |
| next check | raw | 194 | 388 | 1.303165 |
| next check | last | 194 | 388 | 1.317417 |
| next check | earlier | 194 | 388 | 1.301442 |
| next check | expertise | 194 | 388 | 1.300266 |
| next check | vigilance | 194 | 388 | 1.287512 |
| next check | enforcement | 194 | 388 | 1.145106 |
| next check | planning | 194 | 388 | 1.13598 |
| next check | history interaction | 194 | 388 | 1.136506 |
| voluntary rework | raw | 194 | 194 | 0.6900682 |
| voluntary rework | last | 194 | 194 | 0.6889384 |
| voluntary rework | earlier | 194 | 194 | 0.7046348 |
| voluntary rework | expertise | 194 | 194 | 0.6968865 |
| voluntary rework | vigilance | 194 | 194 | 0.6640112 |
| voluntary rework | enforcement | 194 | 194 | 0.6886708 |
| voluntary rework | planning | 194 | 194 | 0.660885 |
| voluntary rework | history interaction | 194 | 194 | 0.6599338 |

**4. Verdict.** **Constructed check.** Checking fell from .628866 to .206186. History interactions saved −.000527 nats for the next check and .000951 for rework. Both intervals cross zero.

**5. Limit.** Artificial rules. Identical visible histories yield identical forecasts under opposite hidden ownership. Preparation and correction remain untested. No ledger row. Earlier measurements retain their original status.

**6. Withholding and release.** Individual records, texts, identities and fitted personal weights stay with the source. All available group statistics are reportable under DC.

**7. Tables and code.** [TP219-removal.json](../../../docs/exchange/r42/dec18b/block-150/results/TP219-removal.json) · [TOMPATHY_0.3_ENGINE_WEEK_PACKET_2026-12-18_B.md](../../../TOMPATHY_0.3_ENGINE_WEEK_PACKET_2026-12-18_B.md) · [w39_dec18b_roles.py](../../../scripts/w39_dec18b_roles.py) · [spark_cpu-plan.json](../../../docs/exchange/r42/dec18b/block-150/spark_cpu-plan.json) · [SECOND_BLOCK.md](../../../docs/exchange/r42/dec18b/SECOND_BLOCK.md) · [Report builder](../../../scripts/r48_reports.py)
