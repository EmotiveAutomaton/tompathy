# R42-TP189-cal · How large must a difference be to survive the simulated noise?

**1. Question and prediction.** How large must a difference be to survive the simulated noise? Use the supplied difference operator. The direct margin is the 95th percentile of absolute differences under noise. The paired margin uses the larger upper percentile under noise or equal differences. Report recovery with each margin applied.

**2. Source and size.** Class P. Simulated recalled events. No reader answers enter this calibration. Six conditions with 40 simulated panels each, 1,000 writer draws and 100 shuffles. The generator treats 550 events per feeling as a minimum. Spark took 5.6755 minutes.

**3. Registered quantities.**

| Condition | Median events A | Median events B | Median difference | Higher | Built at direct margin | Separates better |
| --- | --- | --- | --- | --- | --- | --- |
| NOTHING | 704 | 701 | -0.002381 | 0 | 0 | 0 |
| D_0.1 | 699 | 696 | 0.110691 | 0.375 | 0.175 | 0 |
| D_0.2 | 687 | 706 | 0.184604 | 0.925 | 0.625 | 0.4 |
| D_0.3 | 707 | 699 | 0.281395 | 1 | 0.85 | 0.925 |
| PAIR | 691 | 693 | 0.36616 | 1 | 1 | 1 |
| EQUAL | 696 | 702 | 0.304225 | 1 | 0.9 | 0.05 |

**4. Verdict.** **calibration.** The direct margin was .092023 and the paired margin .136205. The first recovered shift was .20, found in 37 of 40 panels. The separate built-column margin was .094017.

**5. Limit.** Whole writers can take simulated event counts above 550. The table uses the calibrated rates in the simulation footer. The attached file also retains the initial rates before those margins were set. This calibration sets no reader eligibility. Each reader must clear its own responsibility check.

**6. Withholding and release.** Individual records, texts, identities and fitted personal weights stay with the source. All available group statistics are reportable under DC.

**7. Tables and code.** [TP189-cal.json](../../../docs/exchange/r42/block-94/results/TP189-cal.json) · [TOMPATHY_0.3_ENGINE_PACKET_2026-12-15.md](../../../TOMPATHY_0.3_ENGINE_PACKET_2026-12-15.md) · [w39_week42_r44_cal.py](../../../scripts/w39_week42_r44_cal.py) · [R42-TP189-bind.md](../../../docs/exchange/r48/R42-TP189-bind.md) · [TP189-cal-worlds.csv](../../../docs/exchange/r42/block-94/tables/TP189-cal-worlds.csv) · [Report builder](../../../scripts/r48_reports.py)
