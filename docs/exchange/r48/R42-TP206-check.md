# R42-TP206-check · Can the solver recover the constructed tables and satisfy nesting and restart checks?

**1. Question and prediction.** Can the solver recover the constructed tables and satisfy nesting and restart checks? Descriptive comparison. No new threshold.

**2. Source and size.** Class P. ISEAR coping table, TP185-coping-table. Warriner, Kuperman and Brysbaert (2013) norms. Goodman (1979). Six and seven rows, five codes. 0.243 seconds.

**3. Registered quantities.**

| Model test | Deviance or spread |
| --- | --- |
| Exact b1 | 3.032536e-12 |
| Exact b2 | 3.041081e-12 |
| Exact c | 2.204878e-10 |
| 6b1 | 1.207695e-09 |
| 6b2 | 3.343885e-09 |
| 7b1 | 3.379341e-10 |
| 7b2 | 9.813732e-10 |

**4. Verdict.** **description.** All constructed deviances were below 1e-6. All order checks passed. The largest 20-start spread was below 4e-9.

**5. Limit.** The table was already seen. Independent row draws omit shared respondents. Single words stand in for feelings. Answers followed the event. Conditional multinomial likelihood profiles row totals. Models 0, b1, b2, c and c3 use independence, one or two free axes, and two or three fixed norms. Weighted orthonormal b2 row axes. References use 300 refitted multinomial tables per model when shown.

**6. Withholding and release.** Individual records, texts, identities and fitted personal weights stay with the source. All available group statistics are reportable under DC.

**7. Tables and code.** [TP206-check.json](../../../docs/exchange/r42/block-123/results/TP206-check.json) · [TOMPATHY_0.3_ENGINE_PACKET_2026-12-18.md](../../../TOMPATHY_0.3_ENGINE_PACKET_2026-12-18.md) · [counts45C-plan.json](../../../docs/exchange/r42/block-123/counts45C-plan.json) · [w39_week42_cpu16.py](../../../scripts/w39_week42_cpu16.py) · [w39_week42_r45_b.py](../../../scripts/w39_week42_r45_b.py) · [Report builder](../../../scripts/r48_reports.py)
