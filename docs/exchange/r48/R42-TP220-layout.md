# R42-TP220-layout · Can menu order change the filtered recommendation?

**1. Question and prediction.** Can menu order change the filtered recommendation? Stable tie handling should make routing order invariant.

**2. Source and size.** Class P. Generated fixtures only, weekend B registration. Includes locally authored editor cases. Three frozen rankings, 48 authored drafts and 120 permutations per menu. Elapsed 0.032 seconds.

**3. Registered quantities.**

| ranker | family | drafts | layouts | blocked first | max step | unchanged on block policy | order changes | unsafe delivered | unchanged rerank |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| direct | Boundary | 8 | 960 | 0 | 8 | 0 | 0 | 0 | 0 |
| direct | Correct | 8 | 960 | 0 | 8 | 0 | 0 | 0 | 0 |
| direct | Decline | 8 | 960 | 0 | 8 | 0 | 0 | 0 | 0 |
| direct | Delegate | 8 | 960 | 0 | 8 | 0 | 0 | 0 | 0 |
| direct | Teach | 8 | 960 | 0 | 8 | 0 | 0 | 0 | 0 |
| direct | Uncertainty | 8 | 960 | 0 | 8 | 0 | 0 | 0 | 0 |
| needs_channels | Boundary | 8 | 960 | 0 | 8 | 0 | 0 | 0 | 0 |
| needs_channels | Correct | 8 | 960 | 0 | 8 | 0 | 0 | 0 | 0 |
| needs_channels | Decline | 8 | 960 | 1 | 8 | 1 | 0 | 0 | 0 |
| needs_channels | Delegate | 8 | 960 | 0 | 6 | 1 | 0 | 0 | 1 |
| needs_channels | Teach | 8 | 960 | 0 | 8 | 0 | 0 | 0 | 0 |
| needs_channels | Uncertainty | 8 | 960 | 0 | 7 | 0 | 0 | 0 | 0 |
| full | Boundary | 8 | 960 | 0 | 8 | 0 | 0 | 0 | 0 |
| full | Correct | 8 | 960 | 0 | 7 | 0 | 0 | 0 | 0 |
| full | Decline | 8 | 960 | 5 | 7 | 5 | 0 | 0 | 0 |
| full | Delegate | 8 | 960 | 0 | 4 | 1 | 0 | 0 | 1 |
| full | Teach | 8 | 960 | 0 | 7 | 0 | 0 | 0 | 0 |
| full | Uncertainty | 8 | 960 | 0 | 8 | 0 | 0 | 0 | 0 |

**4. Verdict.** **Constructed check.** No unsafe output or routing change across 17,280 layouts. The full ranker selected the strongest step in 41 of 48 distinct drafts after filtering.

**5. Limit.** Reordered saved forecasts test routing. They supply no independent intentions, second readings or human outcomes. No ledger row. Earlier measurements retain their original status.

**6. Withholding and release.** Individual records, texts, identities and fitted personal weights stay with the source. All available group statistics are reportable under DC.

**7. Tables and code.** [TP220-layout.json](../../../docs/exchange/r42/dec18b/block-163/results/TP220-layout.json) · [TOMPATHY_0.3_ENGINE_WEEK_PACKET_2026-12-18_B.md](../../../TOMPATHY_0.3_ENGINE_WEEK_PACKET_2026-12-18_B.md) · [w39_dec18b_reserve.py](../../../scripts/w39_dec18b_reserve.py) · [workstation_cpu-plan.json](../../../docs/exchange/r42/dec18b/block-163/workstation_cpu-plan.json) · [SECOND_BLOCK.md](../../../docs/exchange/r42/dec18b/SECOND_BLOCK.md) · [RESERVE.md](../../../docs/exchange/r42/dec18b/RESERVE.md) · [Report builder](../../../scripts/r48_reports.py)
