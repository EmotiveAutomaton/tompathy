# R42-TP187-cal · Can the test detect when intensity follows closeness to the matching feeling?

**1. Question and prediction.** Can the test detect when intensity follows closeness to the matching feeling? Fit five writer-disjoint sets of feeling averages. Compare partial ranks within each feeling and weight by event count. Draw whole writers 2,000 times per panel with fixed corners. Select synthetic slopes on separate noise. Use the larger null 95th percentile as the nonnegative margin. Require the own interval above zero, its estimate above the margin and the other estimate below it.

**2. Source and size.** Class P. One hundred synthetic panels with the grouping of 6,600 recalled events, 2,379 writers and 13 feelings. No observed intensity values enter. Each condition has 20 panels. Spark took 2.083095 minutes. Fewer than two hits are allowed per null. A planted setting needs 16 hits.

**3. Registered quantities.**

| Condition or target | Panels | Median matching link | Median other link | Hits |
| --- | --- | --- | --- | --- |
| matter | 20 | 0.008706 | -0.0008 | 1 |
| radius | 20 | -0.014554 | -0.536012 | 0 |
| 0.1 | 20 | 0.095337 | 0.005088 | 17 |
| 0.2 | 20 | 0.200244 | 0.008687 | 19 |
| 0.3 | 20 | 0.293111 | 0.011383 | 14 |

**4. Verdict.** **calibration.** The margin was .020331. The importance and radius nulls passed once and zero times. The smallest recovered target was .10 with 17 hits. The .20 and .30 targets gave 19 and 14 hits. This opens the registered observed comparison.

**5. Limit.** Recovery was uneven. Requiring the other link below the margin can limit detections even at the largest target. Do not treat a larger target as automatically easier. The earlier construction check tuned its outcomes. Here a fresh independent outcome follows each selected slope.

**6. Withholding and release.** Individual records, texts, identities and fitted personal weights stay with the source. All available group statistics are reportable under DC.

**7. Tables and code.** [TP187-cal.json](../../../docs/exchange/r42/block-103/results/TP187-cal.json) · [TOMPATHY_0.3_ENGINE_PACKET_2026-12-15.md](../../../TOMPATHY_0.3_ENGINE_PACKET_2026-12-15.md) · [w39_week42_r44_gradient.py](../../../scripts/w39_week42_r44_gradient.py) · [R42-TP187-build.md](../../../docs/exchange/r48/R42-TP187-build.md) · [TP187-cal-worlds.csv](../../../docs/exchange/r42/block-103/tables/TP187-cal-worlds.csv) · [Report builder](../../../scripts/r48_reports.py)
