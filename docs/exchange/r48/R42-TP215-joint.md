# R42-TP215-joint · Does the augmented model transfer across writers and prompts together?

**1. Question and prediction.** Does the augmented model transfer across writers and prompts together? The gain may depend on how often each prompt appears.

**2. Source and size.** Class P. CoAuthor (Lee, Liang and Yang), held display logs and TP19 ledger. Local analysis and aggregate reporting only. 1,628 displayed menus across 13 held writers and 20 tasks. Five prompt buckets. Elapsed 5.115 seconds.

**3. Registered quantities.**

| added to ordinary | nats | writer gain | lo | hi | task gain | lo task | hi task | half 1 | half 2 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| ordinary | 1.720313 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| gate only | 1.718946 | 0.001366722 | -0.0005877837 | 0.003743589 | 0.000323688 | -0.0004830522 | 0.001083683 | 0.001872384 | 0.0007767824 |
| option only | 1.715794 | 0.004518738 | 0.0007101341 | 0.00907756 | 0.0005552823 | -0.0007272066 | 0.001829182 | 0.007278428 | 0.001299099 |
| both | 1.714427 | 0.00588546 | 0.001178678 | 0.01217946 | 0.0008789703 | -0.0006065276 | 0.002134354 | 0.009150812 | 0.002075882 |

**4. Verdict.** **Description.** At .03, writer gain was .005885 [ .001179, .012179 ]. Task gain .000879 [−.000607, .002134]. Zero of 200 rotations passed.

**5. Limit.** These writers and tasks were exposed in prior analyses. Only the focal option logits rotate. A task-general gain is unestablished. No ledger row. Earlier measurements retain their original status.

**6. Withholding and release.** Individual records, texts, identities and fitted personal weights stay with the source. All available group statistics are reportable under DC.

**7. Tables and code.** [TP215-joint.json](../../../docs/exchange/r42/dec18b/block-162/results/TP215-joint.json) · [TOMPATHY_0.3_ENGINE_WEEK_PACKET_2026-12-18_B.md](../../../TOMPATHY_0.3_ENGINE_WEEK_PACKET_2026-12-18_B.md) · [w39_dec18b_joint.py](../../../scripts/w39_dec18b_joint.py) · [workstation_cpu-plan.json](../../../docs/exchange/r42/dec18b/block-162/workstation_cpu-plan.json) · [SECOND_BLOCK.md](../../../docs/exchange/r42/dec18b/SECOND_BLOCK.md) · [JOINT.md](../../../docs/exchange/r42/dec18b/JOINT.md) · [Report builder](../../../scripts/r48_reports.py)
