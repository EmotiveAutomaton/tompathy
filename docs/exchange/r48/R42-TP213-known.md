# R42-TP213-known · Can the comparison distinguish order bias from an identical twin?

**1. Question and prediction.** Can the comparison distinguish order bias from an identical twin? Order affects the raw vote. A twin must match its original.

**2. Source and size.** Class P. Generated fixtures only, under the weekend B registration. 50 invented people and 12 decisions in each of seven worlds. Elapsed 0.004 seconds.

**3. Registered quantities.**

| World | People | Decisions | Raw order bias | Adapted Brier |
| --- | --- | --- | --- | --- |
| null | 50 | 600 | 0 | 0.2180858 |
| taste | 50 | 600 | 0 | 0.1998861 |
| drift | 50 | 600 | 0 | 0.2175929 |
| compliance | 50 | 600 | 0 | 0.28206 |
| order | 50 | 600 | 0.3909037 | 0.2389494 |
| twin | 50 | 600 | 0 | 0.2180858 |
| reversal | 50 | 600 | 0 | 0.2261778 |

**4. Verdict.** **Constructed check.** The null and its twin both gave .218086 Brier loss. The order case had .390904 mean raw asymmetry.

**5. Limit.** These are code checks, with no sensitivity gate or tested human label. No ledger row. No change to any previously filed gate.

**6. Withholding and release.** Individual records, texts, identities and fitted personal weights stay with the source. All available group statistics are reportable under DC.

**7. Tables and code.** [TP213-known.json](../../../docs/exchange/r42/dec18b/block-136/results/TP213-known.json) · [TOMPATHY_0.3_ENGINE_WEEK_PACKET_2026-12-18_B.md](../../../TOMPATHY_0.3_ENGINE_WEEK_PACKET_2026-12-18_B.md) · [w39_dec18b_math.py](../../../scripts/w39_dec18b_math.py) · [spark_cpu-plan.json](../../../docs/exchange/r42/dec18b/block-136/spark_cpu-plan.json) · [Report builder](../../../scripts/r48_reports.py)
