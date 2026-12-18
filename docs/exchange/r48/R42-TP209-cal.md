# R42-TP209-cal · Do the two readers agree on which requests are unclear?

**1. Question and prediction.** Do the two readers agree on which requests are unclear? Agreement must reach .60 before testing the proposed association.

**2. Source and size.** Class P. Arena gate requests. G66 and Q92. 600 gate requests, excluding the 294 contrasts. 0.155 seconds.

**3. Registered quantities.**

| Compared | Missing in gate | W positives | Reference positives | Kappa | Shuffle low | Shuffle median | Shuffle high |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 581 | 19 | 107 | 146 | 0.3826037 | -0.08922755 | 0.00112312 | 0.09147379 |

**4. Verdict.** **gate failed.** Agreement was 0.382603737, below .60. Calibration and the 294-request outcome comparison stayed closed.

**5. Limit.** The 19 missing marks are excluded. No win rates or contrast estimates were calculated for this test. Require unrounded Cohen kappa of at least .60. Compare complete pairs only. Show the 2.5th, 50th and 97.5th percentiles after 200 permutations. The shuffle interval describes chance agreement.

**6. Withholding and release.** Individual records, texts, identities and fitted personal weights stay with the source. All available group statistics are reportable under DC.

**7. Tables and code.** [TP209-cal.json](../../../docs/exchange/r42/block-123/results/TP209-cal.json) · [TOMPATHY_0.3_ENGINE_PACKET_2026-12-18.md](../../../TOMPATHY_0.3_ENGINE_PACKET_2026-12-18.md) · [clarity45A-plan.json](../../../docs/exchange/r42/block-123/clarity45A-plan.json) · [w39_week42_cpu16.py](../../../scripts/w39_week42_cpu16.py) · [w39_week42_r45_b.py](../../../scripts/w39_week42_r45_b.py) · [w39_week42_r45_clarity.py](../../../scripts/w39_week42_r45_clarity.py) · [R42-G66.md](../../../docs/exchange/r48/R42-G66.md) · [w39_week42_r44_gate.py](../../../scripts/w39_week42_r44_gate.py) · [Report builder](../../../scripts/r48_reports.py)
