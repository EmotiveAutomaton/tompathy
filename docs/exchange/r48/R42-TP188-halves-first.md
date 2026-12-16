# R42-TP188-halves-first · Which channel gains hold in both halves of writers?

**1. Question and prediction.** Which channel gains hold in both halves of writers? Hold out whole writers in five folds. Compare the channel score against log word count alone, then add the remaining nine scores. Use 2,000 writer draws and 200 shuffles. Compare each fitted direction with 200 fixed rotations on the same vectors.

**2. Source and size.** Class P. Recalled events with the writer’s five-step intensity rating. The original event-specific Q21 panel reproduced all nine varying columns in their keyed order. Six named feelings, twelve half-sample comparisons, split by the registered hash of the original writer key. The calibrated margin is .089697. Spark took 0.39813 minutes for this unit.

**3. Registered quantities.**

| Feeling | Writers split | Reading | Reports | Writers | Gain | 95% interval | Rotation band | Other nine gain | Other nine interval | Operator | Reason |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| anger | Half 1 | RAGE | 305 | 260 | 0.04547 | [-0.03072, 0.12529] | [-0.05933, 0.14546] | 0.13647 | [0.01944, 0.25183] | Could not say | mean gain 0.0455 [-0.0307, 0.1253], band [-0.0593, 0.1455] |
| anger | Half 2 | RAGE | 245 | 216 | 0.22062 | [0.09154, 0.34329] | [-0.04137, 0.29526] | 0.11391 | [-0.01901, 0.25219] | Missed | mean gain 0.2206 [0.0915, 0.3433], band [-0.0414, 0.2953]; gain is inside the band |
| fear | Half 1 | FEAR | 304 | 258 | -0.01441 | [-0.03768, 0.00543] | [-0.04603, 0.06253] | -0.01724 | [-0.10154, 0.06964] | Missed | mean gain -0.0144 [-0.0377, 0.0054], band [-0.0460, 0.0625]; interval high end below m 0.0897 |
| fear | Half 2 | FEAR | 246 | 218 | 0.05334 | [-0.01299, 0.12762] | [-0.07640, 0.09074] | 0.01249 | [-0.11656, 0.13357] | Could not say | mean gain 0.0533 [-0.0130, 0.1276], band [-0.0764, 0.0907] |
| sadness | Half 1 | SADNESS | 254 | 229 | 0.13129 | [0.00272, 0.26219] | [-0.06618, 0.13121] | -0.00182 | [-0.10184, 0.09144] | Met | mean gain 0.1313 [0.0027, 0.2622], band [-0.0662, 0.1312]; interval above zero; above the band; at least m 0.0897 |
| sadness | Half 2 | SADNESS | 296 | 264 | 0.14889 | [0.02098, 0.26906] | [-0.05359, 0.14318] | -0.01361 | [-0.09339, 0.06323] | Met | mean gain 0.1489 [0.0210, 0.2691], band [-0.0536, 0.1432]; interval above zero; above the band; at least m 0.0897 |
| shame | Half 1 | SHAME | 139 | 127 | 0.00000 | [0.00000, 0.00000] | Unavailable | 0.12883 | [-0.03413, 0.27657] | Description | Constant score without a fitted head |
| shame | Half 2 | SHAME | 136 | 125 | 0.00000 | [0.00000, 0.00000] | Unavailable | 0.04960 | [-0.15018, 0.24044] | Description | Constant score without a fitted head |
| pride | Half 1 | PRIDE | 274 | 243 | 0.11750 | [0.01430, 0.21767] | [-0.02836, 0.14900] | 0.10274 | [-0.02037, 0.22025] | Missed | mean gain 0.1175 [0.0143, 0.2177], band [-0.0284, 0.1490]; gain is inside the band |
| pride | Half 2 | PRIDE | 276 | 250 | -0.01943 | [-0.05708, 0.01703] | [-0.03504, 0.14549] | 0.16733 | [0.03509, 0.30274] | Missed | mean gain -0.0194 [-0.0571, 0.0170], band [-0.0350, 0.1455]; interval high end below m 0.0897 |
| disgust | Half 1 | DISGUST | 286 | 244 | 0.03683 | [-0.02938, 0.09707] | [-0.07514, 0.13262] | -0.05208 | [-0.14544, 0.04338] | Could not say | mean gain 0.0368 [-0.0294, 0.0971], band [-0.0751, 0.1326] |
| disgust | Half 2 | DISGUST | 264 | 232 | -0.01143 | [-0.03248, 0.00542] | [-0.05029, 0.05420] | -0.02468 | [-0.12348, 0.07217] | Missed | mean gain -0.0114 [-0.0325, 0.0054], band [-0.0503, 0.0542]; interval high end below m 0.0897 |

**4. Verdict.** **description.** The two half-sample decisions give anger (could not say), fear (could not say), sadness (met), shame (description), pride (missed), disgust (could not say).

**5. Limit.** SHAME is constant in this frozen source and carries no rotated band or decision. Additional scores are descriptive. All links concern rated reports, not a writer’s general emotional strength. The registered half rule requires two operator misses for a miss. A full-panel pass needs gains above both half bands.

**6. Withholding and release.** Individual records, texts, identities and fitted personal weights stay with the source. All available group statistics are reportable under DC.

**7. Tables and code.** [TP188-halves-first.json](../../../docs/exchange/r42/block-107/results/TP188-halves-first.json) · [TOMPATHY_0.3_ENGINE_PACKET_2026-12-15.md](../../../TOMPATHY_0.3_ENGINE_PACKET_2026-12-15.md) · [w39_week42_r44_ranking.py](../../../scripts/w39_week42_r44_ranking.py) · [R42-TP188-cal-first.md](../../../docs/exchange/r48/R42-TP188-cal-first.md) · [Report builder](../../../scripts/r48_reports.py)
