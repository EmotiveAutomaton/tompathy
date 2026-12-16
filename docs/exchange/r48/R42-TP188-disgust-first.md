# R42-TP188-disgust-first · Does DISGUST rank intensity within disgust reports beyond length?

**1. Question and prediction.** Does DISGUST rank intensity within disgust reports beyond length? Hold out whole writers in five folds. Compare the channel score against log word count alone, then add the remaining nine scores. Use 2,000 writer draws and 200 shuffles. Compare each fitted direction with 200 fixed rotations on the same vectors.

**2. Source and size.** Class P. Recalled events with the writer’s five-step intensity rating. The original event-specific Q21 panel reproduced all nine varying columns in their keyed order. 550 reports from 476 writers. The calibrated margin is .089697. Spark took 0.07861 minutes for this unit.

**3. Registered quantities.**

| Feeling | Writers split | Reading | Reports | Writers | Gain | 95% interval | Rotation band | Other nine gain | Other nine interval | Operator | Reason |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| disgust | All | DISGUST | 550 | 476 | -0.01643 | [-0.04070, 0.00404] | [-0.03375, 0.05962] | -0.04385 | [-0.10761, 0.02202] | Missed | mean gain -0.0164 [-0.0407, 0.0040], band [-0.0338, 0.0596]; interval high end below m 0.0897 |
| disgust | Half 1 | DISGUST | 286 | 244 | 0.03683 | [-0.02938, 0.09707] | [-0.07514, 0.13262] | -0.05208 | [-0.14544, 0.04338] | Could not say | mean gain 0.0368 [-0.0294, 0.0971], band [-0.0751, 0.1326] |
| disgust | Half 2 | DISGUST | 264 | 232 | -0.01143 | [-0.03248, 0.00542] | [-0.05029, 0.05420] | -0.02468 | [-0.12348, 0.07217] | Missed | mean gain -0.0114 [-0.0325, 0.0054], band [-0.0503, 0.0542]; interval high end below m 0.0897 |

**4. Verdict.** **could not say.** The full-panel gain is -0.01643. The operator returned missed on the full panel and could not say and missed in the two halves. The combined reading is could not say.

**5. Limit.** SHAME is constant in this frozen source and carries no rotated band or decision. Additional scores are descriptive. All links concern rated reports, not a writer’s general emotional strength. A positive decision requires a full-panel pass and both half gains above their bands. A miss requires two operator misses in the halves. The final decision uses the paired half receipt from the same block.

**6. Withholding and release.** Individual records, texts, identities and fitted personal weights stay with the source. All available group statistics are reportable under DC.

**7. Tables and code.** [TP188-disgust-first.json](../../../docs/exchange/r42/block-107/results/TP188-disgust-first.json) · [TOMPATHY_0.3_ENGINE_PACKET_2026-12-15.md](../../../TOMPATHY_0.3_ENGINE_PACKET_2026-12-15.md) · [w39_week42_r44_ranking.py](../../../scripts/w39_week42_r44_ranking.py) · [R42-TP188-cal-first.md](../../../docs/exchange/r48/R42-TP188-cal-first.md) · [TP188-halves-first.json](../../../docs/exchange/r42/block-107/results/TP188-halves-first.json) · [Report builder](../../../scripts/r48_reports.py)
