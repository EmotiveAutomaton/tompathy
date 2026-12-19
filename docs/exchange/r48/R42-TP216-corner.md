# R42-TP216-corner · Which sampling rule improves on random selection?

**1. Question and prediction.** Which sampling rule improves on random selection? High-margin cases may help less than disagreements.

**2. Source and size.** Class P. Generated fixtures only, weekend B registration. Six independent worlds, 800 reference and 400 additional labels, 2,400 held people per world. Elapsed 0.229 seconds.

**3. Registered quantities.**

| selection | worlds | additional labels | test per world | nats | gain vs random | worst world | best world |
| --- | --- | --- | --- | --- | --- | --- | --- |
| winning margin | 6 | 400 | 2400 | 1.085312 | 0.0007631398 | -0.004741418 | 0.007769384 |
| terminal tie | 6 | 400 | 2400 | 1.084739 | 0.00133596 | -0.003330671 | 0.006049238 |
| other centre | 6 | 400 | 2400 | 1.081079 | 0.004996336 | -0.006572526 | 0.01211947 |
| intensity | 6 | 400 | 2400 | 1.08163 | 0.004445124 | -0.004678208 | 0.01263829 |
| random | 6 | 400 | 2400 | 1.086075 | 0 | 0 | 0 |
| disagreement | 6 | 400 | 2400 | 1.08252 | 0.00355473 | -0.002150731 | 0.008022001 |

**4. Verdict.** **Constructed check.** Conventional distance led by .00499634 nats over random. Every nonrandom rule had at least one adverse world.

**5. Limit.** Sampling screen only. No threshold rounding. An independent check follows in TP216-replication. No ledger row. Earlier measurements retain their original status.

**6. Withholding and release.** Individual records, texts, identities and fitted personal weights stay with the source. All available group statistics are reportable under DC.

**7. Tables and code.** [TP216-corner.json](../../../docs/exchange/r42/dec18b/block-150/results/TP216-corner.json) · [TOMPATHY_0.3_ENGINE_WEEK_PACKET_2026-12-18_B.md](../../../TOMPATHY_0.3_ENGINE_WEEK_PACKET_2026-12-18_B.md) · [w39_dec18b_roles.py](../../../scripts/w39_dec18b_roles.py) · [spark_cpu-plan.json](../../../docs/exchange/r42/dec18b/block-150/spark_cpu-plan.json) · [SECOND_BLOCK.md](../../../docs/exchange/r42/dec18b/SECOND_BLOCK.md) · [Report builder](../../../scripts/r48_reports.py)
