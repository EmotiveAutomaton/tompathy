# Job A · December 21 · First hour

This pre-outage measurement is preserved. The [December 21 return](../../THEORY_RETURN_2026-12-21.md#recovery-after-the-power-outage) gives the verified restart and revised estimates.

**2,946 replies in the first 3,600 active seconds.** The reader returned all eight fields on 2,886 replies (97.96%). The last included call ended at 3,599.885 cumulative seconds. Time between calls is excluded.

The roster contains 158,929 previously unrated messages from the Wikipedia Talk Corpus via ConvoKit (CC BY-SA 4.0). Q80, Q81 and Q93 already covered 232,365 of 391,294 messages. A reads 73,288 replies before 85,641 other messages. The order within each group uses seed 0.

At 12:48:01 Pacific the reader had saved **7,381 replies**, including **7,212 valid readings**. The roster, protocol, every saved index, valid count and call time were checked on Spark. The same worker continued from [job B](../../r48/R43-B.md) with the GPU lease held. The exit and release checks for that worker are due after A finishes.

| Timing based on observed progress | Estimate in Pacific time |
| --- | --- |
| 20,000 completed replies, the earliest point for TP237-other | December 21 around 17:04 |
| Full roster, if the later messages take as long | December 23 around 16:06 |

The estimates use 2,954 messages per wall hour from B’s finish at 10:18:07, including the handoff. At this rate 151,548 remaining messages need about 51.3 hours. The second group can change that rate. Only TP237-other can use A’s readings. There is no job behind A.

| Record | SHA-256 |
| --- | --- |
| Queue for B then A | `ed048242dd8da371c4c46b567ee122bb783fc0194fa7703f19641e3825429867` |
| Roster binding | `a575f8cacdb7d9797aeeae7f387db0926fa600cc98996ae0cecf54d6a5bc366a` |
| Protocol | `2dc4b1011ecc700eade1625001605ff06b4f09e171f4632bd158c0667f5bd812` |
| First active-hour prefix | `da5c8c4ce43c6a5b953c3424112b41f78bb444ae51ac564387d2242c46f22b36` |
