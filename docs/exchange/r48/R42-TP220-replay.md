# R42-TP220-replay · Can the frozen ranker beat the original two-part predictor?

**1. Question and prediction.** Can the frozen ranker beat the original two-part predictor? A weaker gate could erase gains from option ranking.

**2. Source and size.** Class P. CoAuthor (Lee, Liang and Yang), held display logs and TP19 ledger. Local analysis and aggregate reporting only. Includes locally authored editor cases. 1,628 exposed displays, 407 dismissals and 48 invented editor drafts. Elapsed 0.205 seconds.

**3. Registered quantities.**

| ranker | displays | taken | joint nats | gate nats | option nats if taken |
| --- | --- | --- | --- | --- | --- |
| direct | 1628 | 1221 | 1.776329 | 0.5439902 | 1.595048 |
| needs_channels | 1628 | 1221 | 1.770288 | 0.5666834 | 1.566077 |
| full | 1628 | 1221 | 1.768224 | 0.5750425 | 1.554817 |

**4. Verdict.** **Description.** The full model lost .045596 nats to the ordinary predictor by writer [−.090715, −.003875]. The mask caught all five prohibited first choices.

**5. Limit.** The gate and conditional averages use different denominators. A preserved commitment cannot establish the writer's intended step. No ledger row. Earlier measurements retain their original status.

**6. Withholding and release.** Individual records, texts, identities and fitted personal weights stay with the source. All available group statistics are reportable under DC.

**7. Tables and code.** [TP220-replay.json](../../../docs/exchange/r42/dec18b/block-149/results/TP220-replay.json) · [TOMPATHY_0.3_ENGINE_WEEK_PACKET_2026-12-18_B.md](../../../TOMPATHY_0.3_ENGINE_WEEK_PACKET_2026-12-18_B.md) · [w39_dec18b_trace.py](../../../scripts/w39_dec18b_trace.py) · [workstation_cpu-plan.json](../../../docs/exchange/r42/dec18b/block-149/workstation_cpu-plan.json) · [SECOND_BLOCK.md](../../../docs/exchange/r42/dec18b/SECOND_BLOCK.md) · [Report builder](../../../scripts/r48_reports.py)
