# R42-TP188-pride-first · Does PRIDE rank intensity within pride reports beyond length?

**1. Question and prediction.** Does PRIDE rank intensity within pride reports beyond length? Hold out whole writers in five folds. Compare the channel score against log word count alone, then add the remaining nine scores. Use 2,000 writer draws and 200 shuffles. Compare each fitted direction with 200 fixed rotations on the same vectors.

**2. Source and size.** Class P. Recalled events with the writer’s five-step intensity rating. The original event-specific Q21 panel reproduced all nine varying columns in their keyed order. 550 reports from 493 writers. The calibrated margin is .089697. Spark took 0.08105 minutes for this unit.

**3. Registered quantities.**

| Feeling | Writers split | Reading | Reports | Writers | Gain | 95% interval | Rotation band | Other nine gain | Other nine interval | Operator | Reason |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| pride | All | PRIDE | 550 | 493 | 0.05644 | [-0.00303, 0.11327] | [-0.02455, 0.11613] | 0.11034 | [0.01483, 0.20068] | Could not say | mean gain 0.0564 [-0.0030, 0.1133], band [-0.0246, 0.1161] |
| pride | Half 1 | PRIDE | 274 | 243 | 0.11750 | [0.01430, 0.21767] | [-0.02836, 0.14900] | 0.10274 | [-0.02037, 0.22025] | Missed | mean gain 0.1175 [0.0143, 0.2177], band [-0.0284, 0.1490]; gain is inside the band |
| pride | Half 2 | PRIDE | 276 | 250 | -0.01943 | [-0.05708, 0.01703] | [-0.03504, 0.14549] | 0.16733 | [0.03509, 0.30274] | Missed | mean gain -0.0194 [-0.0571, 0.0170], band [-0.0350, 0.1455]; interval high end below m 0.0897 |

**4. Verdict.** **missed.** The full-panel gain is 0.05644. The operator returned could not say on the full panel and missed and missed in the two halves. The combined reading is missed.

**5. Limit.** SHAME is constant in this frozen source and carries no rotated band or decision. Additional scores are descriptive. All links concern rated reports, not a writer’s general emotional strength. A positive decision requires a full-panel pass and both half gains above their bands. A miss requires two operator misses in the halves. The final decision uses the paired half receipt from the same block.

**6. Withholding and release.** Individual records, texts, identities and fitted personal weights stay with the source. All available group statistics are reportable under DC.

**7. Tables and code.** [TP188-pride-first.json](../../../docs/exchange/r42/block-107/results/TP188-pride-first.json) · [TOMPATHY_0.3_ENGINE_PACKET_2026-12-15.md](../../../TOMPATHY_0.3_ENGINE_PACKET_2026-12-15.md) · [w39_week42_r44_ranking.py](../../../scripts/w39_week42_r44_ranking.py) · [R42-TP188-cal-first.md](../../../docs/exchange/r48/R42-TP188-cal-first.md) · [TP188-halves-first.json](../../../docs/exchange/r42/block-107/results/TP188-halves-first.json) · [Report builder](../../../scripts/r48_reports.py)
