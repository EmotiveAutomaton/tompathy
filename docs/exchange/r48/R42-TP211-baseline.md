# R42-TP211-baseline · Does the first-token control preserve length and signed gradient projection on a known example?

**1. Question and prediction.** Does the first-token control preserve length and signed gradient projection on a known example? Use the difference of log probabilities for two alternative first tokens. Hold the component along its gradient fixed and draw 200 random orthogonal components of the required length.

**2. Source and size.** Class P. Invented 16-dimensional states and three toy logits. The fixture ran inside the TP211 binding and contributes no additional model observation. One analytic gradient, 200 matched draws and a separate constructed six-channel ranking check.

**3. Registered quantities.**

| Constructed check | Result |
| --- | --- |
| Largest gradient error | 0 |
| Largest norm error | 2.220446e-16 |
| Largest signed projection error | 2.220446e-16 |
| Correct centre and corner rankings out of 12 | 12 |
| Tied ranking AUC | 0.5 |
| Real reader changes | 0 |

**4. Verdict.** **engineering check.** All 200 controls preserved both quantities within 1e-12 in the constructed example.

**5. Limit.** The actual layer gradient and single-token openings remain unverified. No reader intervention was evaluated. The known-answer rankings are not estimates for the 660 passages. This tests the matched-control calculation only. It shares the TP211-bind receipt. No ledger row.

**6. Withholding and release.** Individual records, texts, identities and fitted personal weights stay with the source. All available group statistics are reportable under DC.

**7. Tables and code.** [TP211-baseline.json](../../../docs/exchange/r42/block-216/results/TP211-baseline.json) · [TOMPATHY_0.3_ENGINE_PACKET_2026-12-18.md](../../../TOMPATHY_0.3_ENGINE_PACKET_2026-12-18.md) · [tp211AccessA-plan.json](../../../docs/exchange/r42/block-216/tp211AccessA-plan.json) · [w39_week42_tp211.py](../../../scripts/w39_week42_tp211.py) · [README.md](../../../docs/exchange/r42/block-216/README.md) · [test_w39_week42_tp211.py](../../../scripts/test_w39_week42_tp211.py) · [Report builder](../../../scripts/r48_reports.py)
