# Round 44 · live units

W CPU exhausted its ready list on December 22 at 17:04:45.471233 Pacific (2026-12-23 01:04:45.471233 UTC). W GPU stays reserved. Spark CPU finished this block at 2026-12-22T17:27:43.334797-08:00 Pacific (2026-12-23T01:27:43.334797+00:00 UTC).

At 02:13 Pacific on December 23, [Round 43 job A](../../r43/dec21a/ROW_STATUS.md) held the Spark GPU with 111,621 of 158,929 rows saved and 107,712 valid. No Round 44 worker is queued. [Checkpoint and remaining work](../../THEORY_RETURN_2026-12-23.md).

Landed means the report and aggregate are filed. Ten of the 42 reports record an unavailable estimate or check. Times measure each worker unit, excluding launch.

| Lane | Unit | Status | Owner and next dependency | Seconds |
|---|---|---|---|---:|
| W | [TP245-bind](../../r48/R44-TP245-bind.md) | Landed | Engine | 281.05 |
| W | [TP245-cal](../../r48/R44-TP245-cal.md) | Landed | Engine | 2.38 |
| W | [TP245-framing](../../r48/R44-TP245-framing.md) | Landed | Engine | 0.14 |
| W | [TP245-polite](../../r48/R44-TP245-polite.md) | Landed | Engine | 0.11 |
| W | [TP245-veto](../../r48/R44-TP245-veto.md) | Landed | Engine | 75.72 |
| W | [TP245-3p](../../r48/R44-TP245-3p.md) | Landed | Engine | 0.00 |
| W | [TP245-cal-deep](../../r48/R44-TP245-cal-deep.md) | Landed | Engine | 11.31 |
| W | [TP245-parity](../../r48/R44-TP245-parity.md) | Landed | Engine | 0.10 |
| B | [TP246-bind](../../r48/R44-TP246-bind.md) | Landed | Engine | 17.24 |
| B | [TP246-cal](../../r48/R44-TP246-cal.md) | Landed | Engine | 2.33 |
| B | [TP246-cadence](../../r48/R44-TP246-cadence.md) | Landed | Engine | 1.25 |
| B | [TP246-split](../../r48/R44-TP246-split.md) | Landed | Engine | 1.08 |
| B | [TP246-fade](../../r48/R44-TP246-fade.md) | Landed | Engine | 0.77 |
| B | [TP246-mechanism](../../r48/R44-TP246-mechanism.md) | Landed | Engine | 0.86 |
| B | [TP246-rapid](../../r48/R44-TP246-rapid.md) | Landed | Engine | 1.47 |
| B | [TP246-cal-deep](../../r48/R44-TP246-cal-deep.md) | Landed | Engine | 10.66 |
| B | [TP246-parity](../../r48/R44-TP246-parity.md) | Landed | Engine | 0.91 |
| W | [TP246-convers-check](../../r48/R44-TP246-convers-check.md) | Landed | Engine | 4.27 |
| B | [TP247-bind](../../r48/R44-TP247-bind.md) | Landed | Engine | 3.94 |
| B | [TP247-cal](../../r48/R44-TP247-cal.md) | Landed | Engine | 0.19 |
| B | [TP247-repair](../../r48/R44-TP247-repair.md) | Landed | Engine | 0.69 |
| B | [TP247-hollow-backfire](../../r48/R44-TP247-hollow-backfire.md) | Landed | Engine | 0.47 |
| B | [TP247-cmv](../../r48/R44-TP247-cmv.md) | Landed | Engine | 12.18 |
| B | [TP247-reserve-A](../../../../scripts/r44_replication.py) | Blocked | Engine · verify the full A roster and release, file R43-A and close Round 43 before one CPU replication | — |
| B | [TP247-cal-deep](../../r48/R44-TP247-cal-deep.md) | Landed | Engine | 0.78 |
| B | [TP247-parity](../../r48/R44-TP247-parity.md) | Landed | Engine | 0.08 |
| B | [TP248-bind](../../r48/R44-TP248-bind.md) | Landed | Engine | 5.21 |
| B | [TP248-cal](../../r48/R44-TP248-cal.md) | Landed | Engine | 1.26 |
| B | [TP248-tally](../../r48/R44-TP248-tally.md) | Landed | Engine | 0.00 |
| W | [TP248-menu-demo](../../r48/R44-TP248-menu-demo.md) | Landed | Engine | 0.66 |
| B | [TP248-cal-deep](../../r48/R44-TP248-cal-deep.md) | Landed | Engine | 4.90 |
| W | [TP249-anxiety-bind](../../r48/R44-TP249-anxiety-bind.md) | Landed | Engine | 1.06 |
| B | [TP249-smorgasbord-bind](../../r48/R44-TP249-smorgasbord-bind.md) | Landed | Engine | 0.49 |
| B | [TP249-cal](../../r48/R44-TP249-cal.md) | Landed | Engine | 29.92 |
| B | [TP249-smorgasbord](../../r48/R44-TP249-smorgasbord.md) | Landed | Engine | 892.61 |
| B | [TP249-anxiety](../../r48/R44-TP249-anxiety.md) | Landed | Engine | 1.50 |
| B | [TP249-oracle](../../r48/R44-TP249-oracle.md) | Landed | Engine | 0.35 |
| B | [TP249-tally](../../r48/R44-TP249-tally.md) | Landed | Engine | 0.01 |
| B | [TP249-cal-deep](../../r48/R44-TP249-cal-deep.md) | Landed | Engine | 75.86 |
| B | [TP250-bind](../../r48/R44-TP250-bind.md) | Landed | Engine | 0.51 |
| B | [TP250-cal](../../r48/R44-TP250-cal.md) | Landed | Engine | 3.97 |
| B | [TP250-room](../../r48/R44-TP250-room.md) | Landed | Engine | 4.04 |
| B | [TP250-cal-deep](../../r48/R44-TP250-cal-deep.md) | Landed | Engine | 15.53 |

TP251 waits on the curator for local weights. TP252 waits on the curator for staging. TP253 and TP254 wait on data collection. None are in the ready queue.
