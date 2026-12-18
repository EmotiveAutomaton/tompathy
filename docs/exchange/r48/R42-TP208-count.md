# R42-TP208-count · How many high-RAGE replies have a later same-person or other-person response?

**1. Question and prediction.** How many high-RAGE replies have a later same-person or other-person response? Descriptive comparison. No new threshold.

**2. Source and size.** Class P. Wikipedia talk pages, CC BY-SA 4.0. Q33 RAGE and Q80/Q81 pleasantness. 391,294 messages, 90,905 evaluation edges. 16.722 seconds.

**3. Registered quantities.**

| Order | Response | Triples | Writers | Median hours |
| --- | --- | --- | --- | --- |
| forward | same-pleasant | 537 | 403 | 13.86667 |
| forward | other-pleasant | 169 | 143 | 11.71667 |
| forward | same-rest | 1550 | 937 | 2.575 |
| forward | other-rest | 444 | 333 | 7.683333 |
| forward | same-unread | 1761 | 987 | 3.533333 |
| forward | other-unread | 840 | 557 | 11.75 |
| forward | none | 5993 | 2349 | 9.233333 |
| reverse | same-pleasant | 609 | 499 | 4 |
| reverse | other-pleasant | 192 | 151 | 26.78333 |
| reverse | same-rest | 2124 | 1395 | 1.758333 |
| reverse | other-rest | 342 | 259 | 19.73333 |
| reverse | same-unread | 2509 | 1567 | 2.116667 |
| reverse | other-unread | 1292 | 763 | 27.15833 |
| reverse | none | 5294 | 1982 | 12.54167 |

**4. Verdict.** **description.** Both orders clear 150 triples and 80 people in both pleasant cells. Of 90,905 eligible edges, 44,216 lack complete readings, including 26 with an earlier missing response. Seed 0 fixes Q93 order.

**5. Limit.** A reader score cannot establish anger or what ended it. People choose whom to answer. The analyst owns registration of any new test. Each order has 21,689 indexes. No next message in seven days removes 8,930 forward and 7,912 reverse. Ties remove 1,465 and 1,415. Keep the first direct reply before the next message. Use each writer’s inclusive 80th percentile and the inclusive upper third of valid edge pleasantness (4 or higher). Unread is separate from lower scores.

**6. Withholding and release.** Individual records, texts, identities and fitted personal weights stay with the source. All available group statistics are reportable under DC.

**7. Tables and code.** [TP208-count.json](../../../docs/exchange/r42/block-123/results/TP208-count.json) · [TOMPATHY_0.3_ENGINE_PACKET_2026-12-18.md](../../../TOMPATHY_0.3_ENGINE_PACKET_2026-12-18.md) · [talk45B-plan.json](../../../docs/exchange/r42/block-123/talk45B-plan.json) · [w39_week42_cpu16.py](../../../scripts/w39_week42_cpu16.py) · [w39_week42_r45_b.py](../../../scripts/w39_week42_r45_b.py) · [w39_week42_r45_talk.py](../../../scripts/w39_week42_r45_talk.py) · [Report builder](../../../scripts/r48_reports.py)
