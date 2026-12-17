# R42-TP199-cal · Can the split comparison detect opposing effects without inventing them?

**1. Question and prediction.** Can the split comparison detect opposing effects without inventing them? Require fewer than two confirmations in each 100 null panels and at least 16 of 20 planted recoveries at a common effect of zero.

**2. Source and size.** Class P. Constructed panels matching the capped message counts and reply share, with fixed halves, length and sender rank. 380 panels, 18,460 addressees per panel. Simulation time 5.972 minutes.

**3. Registered quantities.**

| Cell | Common effect | Typed effect | Panels | Any confirmed | Planted recovered | Void fits |
| --- | --- | --- | --- | --- | --- | --- |
| NOTHING | 0 | 0 | 100 | 0 | 0 | 0 |
| ONE- | -0.3 | 0 | 100 | 0 | 0 | 0 |
| ONE+ | 0.3 | 0 | 100 | 0 | 0 | 0 |
| TWO.1 | 0 | 0.1 | 20 | 20 | 20 | 0 |
| TWO.2 | 0 | 0.2 | 20 | 20 | 20 | 0 |
| TWO.4 | 0 | 0.4 | 20 | 20 | 20 | 0 |
| TWO.4+ | 0.3 | 0.4 | 20 | 20 | 20 | 0 |

**4. Verdict.** **passed.** No null panel confirmed a crossing. At the smallest planted size tested, 0.1, all 20 recovered the two intended directions.

**5. Limit.** These are simulated controls. Their independent noise and planted effects do not describe the unknown measurement error or effects in the real conversations. TP79 asked about rank. This comparison uses types of incoming message. No literature search or novelty claim.

**6. Withholding and release.** Individual records, texts, identities and fitted personal weights stay with the source. All available group statistics are reportable under DC.

**7. Tables and code.** [TP199-cal.json](../../../docs/exchange/r42/block-113/results/TP199-cal.json) · [TOMPATHY_0.3_ENGINE_PACKET_2026-12-16.md](../../../TOMPATHY_0.3_ENGINE_PACKET_2026-12-16.md) · [w39_week42_answer_count.py](../../../scripts/w39_week42_answer_count.py) · [w39_week42_crossing.py](../../../scripts/w39_week42_crossing.py) · [w39_week42_cpu16.py](../../../scripts/w39_week42_cpu16.py) · [Report builder](../../../scripts/r48_reports.py)
