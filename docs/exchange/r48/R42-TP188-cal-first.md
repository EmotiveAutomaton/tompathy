# R42-TP188-cal-first · Which planted intensity links clear the first panel’s ranking test?

**1. Question and prediction.** Which planted intensity links clear the first panel’s ranking test? Preserve writer group sizes and exact intensity step counts. Generate log length with the observed correlation. Use five writer folds, 50 rotations, 2,000 writer draws and 200 shuffles. Take the largest 95th percentile over six null cells. Require at least 16 hits per 20 panels.

**2. Source and size.** Class P. Synthetic panels match shame with 275 events and 252 writers, and sadness with 550 events and 493 writers. Among ties choose more writers, then the larger absolute length link. Fourteen cells and 280 panels. Spark took 3.099084 minutes.

**3. Registered quantities.**

| Shape | Condition | Panels | Hits | Median gain | 95th percentile | Void |
| --- | --- | --- | --- | --- | --- | --- |
| shame | noise | 20 | 0 | -0.00291126 | 0.08048684 | 0 |
| shame | length | 20 | 1 | -0.01863124 | 0.08969663 | 0 |
| shame | typical | 20 | 0 | 0.002951948 | 0.0584149 | 0 |
| shame | 0.1 | 20 | 7 | 0.08667037 | 0.2105864 | 0 |
| shame | 0.15 | 20 | 7 | 0.1021299 | 0.2595399 | 0 |
| shame | 0.2 | 20 | 16 | 0.1857155 | 0.2856033 | 0 |
| shame | 0.3 | 20 | 20 | 0.31298 | 0.4483195 | 0 |
| sadness | noise | 20 | 0 | -0.004501303 | 0.0138973 | 0 |
| sadness | length | 20 | 0 | -0.01071807 | 0.00347436 | 0 |
| sadness | typical | 20 | 0 | -0.01276409 | 0.03348035 | 0 |
| sadness | 0.1 | 20 | 2 | 0.04136208 | 0.09802957 | 0 |
| sadness | 0.15 | 20 | 9 | 0.08901353 | 0.1510286 | 0 |
| sadness | 0.2 | 20 | 15 | 0.1368242 | 0.2112821 | 0 |
| sadness | 0.3 | 20 | 20 | 0.2534988 | 0.3308064 | 0 |

**4. Verdict.** **calibration.** The margin is .089697. The smallest recovered targets were .20 at 275 events and .30 at 550. Both recovered .30 in all 20 panels.

**5. Limit.** The simulation checks the sample sizes. A fitted head and its rotated band are still needed for a decision on actual reports. Of the six null conditions, length at the smaller size passed once. All other null counts were zero.

**6. Withholding and release.** Individual records, texts, identities and fitted personal weights stay with the source. All available group statistics are reportable under DC.

**7. Tables and code.** [TP188-cal-first.json](../../../docs/exchange/r42/block-106/results/TP188-cal-first.json) · [TOMPATHY_0.3_ENGINE_PACKET_2026-12-15.md](../../../TOMPATHY_0.3_ENGINE_PACKET_2026-12-15.md) · [w39_week42_r44_strength.py](../../../scripts/w39_week42_r44_strength.py) · [R42-TP188-build.md](../../../docs/exchange/r48/R42-TP188-build.md) · [TP188-cal-first-worlds.csv](../../../docs/exchange/r42/block-106/tables/TP188-cal-first-worlds.csv) · [Report builder](../../../scripts/r48_reports.py)
