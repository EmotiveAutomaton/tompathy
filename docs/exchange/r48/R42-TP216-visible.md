# R42-TP216-visible · Do sparse summaries predict dismissal or the final recorded display?

**1. Question and prediction.** Do sparse summaries predict dismissal or the final recorded display? Direct timing and menu features may suffice.

**2. Source and size.** Class P. CoAuthor (Lee, Liang and Yang), held display logs and TP19 ledger. Local analysis and aggregate reporting only. 13 held writers. 1,628 known decisions and 2,004 displays with identifiable order. Elapsed 1.558 seconds.

**3. Registered quantities.**

| target | model | held | positive | development nats | test nats | under 30s left | nats excluding under 30s |
| --- | --- | --- | --- | --- | --- | --- | --- |
| dismiss | ordinary | 1628 | 407 | 0.505274 | 0.5213096 | 36 | 0.5168826 |
| dismiss | random | 1628 | 407 | 0.4974392 | 0.5170429 | 36 | 0.5121589 |
| dismiss | smooth | 1628 | 407 | 0.4983766 | 0.5158605 | 36 | 0.5102827 |
| dismiss | sparse | 1628 | 407 | 0.5129078 | 0.5288301 | 36 | 0.5248662 |
| lastDisplay | ordinary | 2004 | 189 | 0.2119372 | 0.3166067 | 40 | 0.2400384 |
| lastDisplay | random | 2004 | 189 | 0.217387 | 0.3208049 | 40 | 0.2392591 |
| lastDisplay | smooth | 2004 | 189 | 0.2141276 | 0.314687 | 40 | 0.2380749 |
| lastDisplay | sparse | 2004 | 189 | 0.2136317 | 0.3162744 | 40 | 0.2404529 |

**4. Verdict.** **Description.** Sparse gain was −.011787 for dismissal [−.028757, .002475] and .000332 for the last display [−.002639, .003399].

**5. Limit.** A final display in the log does not identify deliberate stopping. The remaining-time sensitivity is a post-hoc subset only. No selective impairment test. No ledger row. Earlier measurements retain their original status.

**6. Withholding and release.** Individual records, texts, identities and fitted personal weights stay with the source. All available group statistics are reportable under DC.

**7. Tables and code.** [TP216-visible.json](../../../docs/exchange/r42/dec18b/block-149/results/TP216-visible.json) · [TOMPATHY_0.3_ENGINE_WEEK_PACKET_2026-12-18_B.md](../../../TOMPATHY_0.3_ENGINE_WEEK_PACKET_2026-12-18_B.md) · [w39_dec18b_trace.py](../../../scripts/w39_dec18b_trace.py) · [workstation_cpu-plan.json](../../../docs/exchange/r42/dec18b/block-149/workstation_cpu-plan.json) · [SECOND_BLOCK.md](../../../docs/exchange/r42/dec18b/SECOND_BLOCK.md) · [Report builder](../../../scripts/r48_reports.py)
