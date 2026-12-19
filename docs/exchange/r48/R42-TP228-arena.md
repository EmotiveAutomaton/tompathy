# R42-TP228-arena · Do both original vote draws still match their blind sides?

**1. Question and prediction.** Do both original vote draws still match their blind sides? Reconcile every original key and both answer sequences.

**2. Source and size.** Class P. LMArena Arena Human Preference 55K, Apache 2.0. Two previously studied conversation panels. 40,000 distinct dialogues with one ballot each. Elapsed 47.885 seconds.

**3. Registered quantities.**

| ballots | decisive | ties | unusable | multi | identical usable |
| --- | --- | --- | --- | --- | --- |
| 20000 | 13759 | 6241 | 78 | 2533 | 103 |
| 20000 | 13843 | 6157 | 76 | 2570 | 81 |

**4. Verdict.** **Description.** The two draws contained 13,759 and 13,843 decisive ballots before eligibility checks.

**5. Limit.** Unusable and identical flags may overlap with ties. The source release combines the two kinds of tie. There is no linked voter history. No ledger row. Earlier exposures and missing evidence remain in force.

**6. Withholding and release.** Individual records, texts, identities and fitted personal weights stay with the source. All available group statistics are reportable under DC.

**7. Tables and code.** [TP228-arena.json](../../../docs/exchange/r42/dec19c/block-172/results/TP228-arena.json) · [TOMPATHY_0.3_ENGINE_CAMPAIGN_PACKET_2026-12-19.md](../../../TOMPATHY_0.3_ENGINE_CAMPAIGN_PACKET_2026-12-19.md) · [w39_dec19c_policy.py](../../../scripts/w39_dec19c_policy.py) · [spark_cpu-plan.json](../../../docs/exchange/r42/dec19c/block-172/spark_cpu-plan.json) · [REGISTRATION.md](../../../docs/exchange/r42/dec19c/REGISTRATION.md) · [Report builder](../../../scripts/r48_reports.py)
