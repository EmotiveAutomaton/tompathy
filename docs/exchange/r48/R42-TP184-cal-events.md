# R42-TP184-cal-events · How much apparent added skill can arise from noise at this sample size?

**1. Question and prediction.** How much apparent added skill can arise from noise at this sample size? Use the registered root mean square coefficient magnitudes and reader agreement. Take the largest 95th percentile across the 11 null conditions. Require recovery at that margin in at least four fifths of the panels in a planted condition.

**2. Source and size.** Class P. crowd-enVENT events. Only simulated panels use the measured settings. 2,379 writers per panel. Each of 11 null conditions used 100 panels and each of six planted conditions used 20. Total 1,220 panels. Calibration 198.2056 minutes on spark, elapsed 198.2162 minutes.

**3. Registered quantities.**

| Writers | Agreement | Pleasantness weight | Length weight | Limiting null condition | Margin | Smallest recovered gain | Planted coefficient | Recovered out of 20 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 2379 | 0.9332842 | 0.3283765 | 0.03964603 | PERFECT_0.8333 | 0.032114 | 0.085935 | 0.3 | 20 |

**4. Verdict.** **calibration.** The noise margin was 0.032114. The first planted gain recovered in at least 16 of 20 panels was 0.085935 (20/20).

**5. Limit.** Each simulated panel models one score. The margin can be conservative for an average across scores. Shared reader errors can still inflate agreement. TP184 applies this margin only to the matching source. The original study estimates and display rule remain unchanged pending the full comparison.

**6. Withholding and release.** Individual records, texts, identities and fitted personal weights stay with the source. All available group statistics are reportable under DC.

**7. Tables and code.** [TP184-cal-events.json](../../../docs/exchange/r42/block-94/results/TP184-cal-events.json) · [TOMPATHY_0.3_ENGINE_PACKET_2026-12-15.md](../../../TOMPATHY_0.3_ENGINE_PACKET_2026-12-15.md) · [TOMPATHY_0.3_ENGINE_ADDENDUM_2026-12-15_B.md](../../../TOMPATHY_0.3_ENGINE_ADDENDUM_2026-12-15_B.md) · [w39_week42_r44_cal.py](../../../scripts/w39_week42_r44_cal.py) · [w39_week42_r44_settings.json](../../../scripts/w39_week42_r44_settings.json) · [R42-TP184-bind.md](../../../docs/exchange/r48/R42-TP184-bind.md) · [TP184-cal-events-worlds.csv](../../../docs/exchange/r42/block-94/tables/TP184-cal-events-worlds.csv) · [Report builder](../../../scripts/r48_reports.py)
