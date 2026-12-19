# R42-TP221-tasks · Can hidden checks validate a transfer exercise?

**1. Question and prediction.** Can hidden checks validate a transfer exercise? Two implementations must agree for every generated input.

**2. Source and size.** Class P. Generated fixtures only, under the weekend B registration. Six numeric operations, ten variants per operation, five vectors each. Elapsed 0.014 seconds.

**3. Registered quantities.**

| operation | split | variants | checks | truncation detected |
| --- | --- | --- | --- | --- |
| sum | practice | 8 | 40 | 39 |
| sum | template holdout | 2 | 10 | 10 |
| mean | practice | 8 | 40 | 40 |
| mean | template holdout | 2 | 10 | 10 |
| minimum | practice | 8 | 40 | 9 |
| minimum | template holdout | 2 | 10 | 3 |
| maximum | practice | 8 | 40 | 11 |
| maximum | template holdout | 2 | 10 | 1 |
| positive | operation holdout | 10 | 50 | 25 |
| range | operation holdout | 10 | 50 | 12 |

**4. Verdict.** **Constructed check.** All 300 reference comparisons agreed. Removing the final value altered 160 answers.

**5. Limit.** A truncated input can preserve the result. A single case is insufficient to assess a formula. No ledger row. No change to any previously filed gate.

**6. Withholding and release.** Individual records, texts, identities and fitted personal weights stay with the source. All available group statistics are reportable under DC.

**7. Tables and code.** [TP221-tasks.json](../../../docs/exchange/r42/dec18b/block-140/results/TP221-tasks.json) · [TOMPATHY_0.3_ENGINE_WEEK_PACKET_2026-12-18_B.md](../../../TOMPATHY_0.3_ENGINE_WEEK_PACKET_2026-12-18_B.md) · [w39_dec18b_world.py](../../../scripts/w39_dec18b_world.py) · [spark_cpu-plan.json](../../../docs/exchange/r42/dec18b/block-140/spark_cpu-plan.json) · [Report builder](../../../scripts/r48_reports.py)
