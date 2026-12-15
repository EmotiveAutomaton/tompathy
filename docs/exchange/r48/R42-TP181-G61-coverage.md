# R42-TP181-G61-coverage · Why were nearly half of the outcome labels missing?

**1. Question and prediction.** Why were nearly half of the outcome labels missing? Verify the registered prompt, byte budget, saved reasons and presence of a response hash. Report usable counts by wording length with ties together.

**2. Source and size.** Class P. TP177 outcome questions as read by W. All 60 items in the blinded outcome list.

**3. Registered quantities.**

| Field | Valid | Empty | Over budget | Outside schema | Shortest quarter | Second | Third | Longest quarter |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| r43_outcome | 31 | 0 | 0 | 29 | 5/20 | 7/12 | 16/20 | 3/8 |

**4. Verdict.** **exploratory.** All 29 missing labels came from responses outside the two-word format. None was lost to the context budget.

**5. Limit.** Coverage cannot establish agreement. No rejected response was recoded. G61 returned 31 complete labels. A format change would require a new panel.

**6. Withholding and release.** Individual records, texts, identities and fitted personal weights stay with the source. All available group statistics are reportable under DC.

**7. Tables and code.** [TP181-G61-coverage.json](../../../docs/exchange/r42/block-75/results/TP181-G61-coverage.json) · [QUESTIONS.md](../../../docs/exchange/r42/block-75/QUESTIONS.md) · [w39_week42_reader_coverage.py](../../../scripts/w39_week42_reader_coverage.py) · [R42-G61.md](../../../docs/exchange/r48/R42-G61.md) · [Report builder](../../../scripts/r48_reports.py)
