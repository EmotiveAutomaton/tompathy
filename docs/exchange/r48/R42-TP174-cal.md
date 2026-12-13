# R42-TP174-cal · What rating difference can the contrast distinguish at the observed group sizes?

**1. Question and prediction.** What rating difference can the contrast distinguish at the observed group sizes? Run the supplied contrast simulation with two groups of 550, holding the original effects, resampling and controls fixed.

**2. Source and size.** Class P. Constructed data at the Crowd-enVENT event counts. 550 events per group and 40 made datasets per cell.

**3. Registered quantities.**

| Quantity | Value |
| --- | --- |
| m_d | 0.092023 |
| m_pair | 0.136205 |
| m_built | 0.094017 |
| smallest planted difference found | D_0.2 |

**4. Verdict.** **calibration complete.** The single-rating margin was .092023 and the paired-difference margin was .136205. The first planted single-rating difference recovered in at least 80% of worlds was .2.

**5. Limit.** These are thresholds for the subsequent event comparison. A planted .1 difference was detected in 15 of 40 worlds. The reference simulation used the default counts. This run used the observed 550 and 550.

**6. Withholding and release.** Individual records, texts, identities and fitted personal weights stay with the source. All available group statistics are reportable under DC.

**7. Tables and code.** [TP174-cal.json](../../../docs/exchange/r42/block-33/results/TP174-cal.json) · [w39_week42_topup_cal.py](../../../scripts/w39_week42_topup_cal.py) · [R42-TP174-bind.md](../../../docs/exchange/r48/R42-TP174-bind.md) · [TP174-cal-worlds.csv](../../../docs/exchange/r42/block-33/tables/TP174-cal-worlds.csv) · [Report builder](../../../scripts/r48_reports.py)
