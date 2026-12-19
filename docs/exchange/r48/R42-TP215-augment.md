# R42-TP215-augment · Do frozen readings help when ordinary covariates remain available?

**1. Question and prediction.** Do frozen readings help when ordinary covariates remain available? Heavy regularization may protect the ordinary gate.

**2. Source and size.** Class P. CoAuthor (Lee, Liang and Yang), held display logs and TP19 ledger. Local analysis and aggregate reporting only. 1,628 exposed displays, 13 held writers, 20 prompts. Four scales tried on development. Elapsed 5.014 seconds.

**3. Registered quantities.**

| multiplier | dev nats | test nats | uptake | option if taken |
| --- | --- | --- | --- | --- |
| 0.03 | 1.742746 | 1.715395 | 0.5281602 | 1.537218 |
| 0.1 | 1.748382 | 1.693749 | 0.5236647 | 1.516741 |
| 0.3 | 1.75941 | 1.692291 | 0.531375 | 1.508283 |
| 1 | 1.772289 | 1.723084 | 0.5628416 | 1.509648 |

**4. Verdict.** **Description.** Development chose .03. Writer gain .007232 [ .002370, .013026 ]. Task gain .001824 [−.000220, .003725]. Twelve of 200 option rotations passed.

**5. Limit.** Candidate rotations leave the uptake gate fixed. The exploratory gain changes with the averaging unit. No independent confirmation. No ledger row. Earlier measurements retain their original status.

**6. Withholding and release.** Individual records, texts, identities and fitted personal weights stay with the source. All available group statistics are reportable under DC.

**7. Tables and code.** [TP215-augment.json](../../../docs/exchange/r42/dec18b/block-160/results/TP215-augment.json) · [TOMPATHY_0.3_ENGINE_WEEK_PACKET_2026-12-18_B.md](../../../TOMPATHY_0.3_ENGINE_WEEK_PACKET_2026-12-18_B.md) · [w39_dec18b_augment.py](../../../scripts/w39_dec18b_augment.py) · [workstation_cpu-plan.json](../../../docs/exchange/r42/dec18b/block-160/workstation_cpu-plan.json) · [SECOND_BLOCK.md](../../../docs/exchange/r42/dec18b/SECOND_BLOCK.md) · [AUGMENT.md](../../../docs/exchange/r42/dec18b/AUGMENT.md) · [Report builder](../../../scripts/r48_reports.py)
