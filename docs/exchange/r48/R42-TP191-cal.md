# R42-TP191-cal · Can matching recover a planted similarity between anxiety and fear?

**1. Question and prediction.** Can matching recover a planted similarity between anxiety and fear? Rematch length and pleasantness deciles within each of 2,000 whole-writer draws. Equalize mass in cells containing all three groups and retain the original equal-word profiles. Require the upper interval below the negative null margin and at least half of every group retained. Use the one-sided null 95th percentile.

**2. Source and size.** Class P. Synthetic panels of 24,850 situations from 810 writers reproduce seven word counts and writer counts. The other 25 reference labels have balanced counts. Writer overlap is simulated. Nineteen simulated tags match the retained panel dimension. The earlier balance-only fixture used 17. Twenty panels per condition and 80 in total. Spark took 2.128499 minutes.

**3. Registered quantities.**

| Plant | Panels | Hits | Median difference | Minimum retained share |
| --- | --- | --- | --- | --- |
| 0 | 20 | 0 | 0.1411245 | 0.9784674 |
| 0.1 | 20 | 14 | -0.8195307 | 1 |
| 0.2 | 20 | 20 | -1.242442 | 0.9797395 |
| 0.3 | 20 | 20 | -1.674005 | 1 |

**4. Verdict.** **calibration.** The margin was .267565. No null panel passed. The .10 plant passed 14 times. Both .20 and .30 passed 20 times. The first reliable plant was .20.

**5. Limit.** Plant size measures the shared signal added to simulated tags. It is not the size of a measured profile difference. The eventual same-source check is provisional because its direction was selected after seeing the original result. The original direction missed. The adjusted estimate preserved its negative sign. This calibration uses no observed rating or vote.

**6. Withholding and release.** Individual records, texts, identities and fitted personal weights stay with the source. All available group statistics are reportable under DC.

**7. Tables and code.** [TP191-cal.json](../../../docs/exchange/r42/block-108/results/TP191-cal.json) · [TOMPATHY_0.3_ENGINE_PACKET_2026-12-15.md](../../../TOMPATHY_0.3_ENGINE_PACKET_2026-12-15.md) · [w39_week42_r44_match.py](../../../scripts/w39_week42_r44_match.py) · [R42-TP191-bind.md](../../../docs/exchange/r48/R42-TP191-bind.md) · [R42-TP191-build.md](../../../docs/exchange/r48/R42-TP191-build.md) · [TP191-cal-worlds.csv](../../../docs/exchange/r42/block-108/tables/TP191-cal-worlds.csv) · [Report builder](../../../scripts/r48_reports.py)
