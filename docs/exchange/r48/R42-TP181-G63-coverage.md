# R42-TP181-G63-coverage · Which answer sides are missing from the second Arena agreement sample?

**1. Question and prediction.** Which answer sides are missing from the second Arena agreement sample? Check the blind roster, both response ledgers, the exact prompt and the byte budget. Split by answer word count at the sample quartiles with ties together. Count the missing side in each incomplete pair.

**2. Source and size.** Class P. The second Arena draw, reader W gate sample. 300 blind battles and 600 answer sides, with two questions per side.

**3. Registered quantities.**

| Field | Valid | Empty | Over budget | Outside schema | Shortest quarter | Second | Third | Longest quarter |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| r42_finished | 537 | 2 | 61 | 0 | 148/150 | 152/152 | 148/149 | 89/149 |
| r43_asks_back | 542 | 2 | 56 | 0 | 148/150 | 152/152 | 149/149 | 93/149 |

**4. Verdict.** **exploratory.** For finish, 61 sides exceeded the byte budget and two were empty. The longer side alone was missing in all 15 one-sided pairs. For asks-back the counts were 56, two and 14. Both questions had usable answers on 537 sides.

**5. Limit.** Coverage cannot establish agreement. No rejected response was recoded. G63 returned 537 finish and 542 asks-back marks. The longest quarter has the least coverage. Any paired agreement describes selected answers.

**6. Withholding and release.** Individual records, texts, identities and fitted personal weights stay with the source. All available group statistics are reportable under DC.

**7. Tables and code.** [TP181-G63-coverage.json](../../../docs/exchange/r42/block-75/results/TP181-G63-coverage.json) · [QUESTIONS.md](../../../docs/exchange/r42/block-75/QUESTIONS.md) · [w39_week42_reader_coverage.py](../../../scripts/w39_week42_reader_coverage.py) · [R42-G63.md](../../../docs/exchange/r48/R42-G63.md) · [TP181-G63-coverage-pairs.csv](../../../docs/exchange/r42/block-75/tables/TP181-G63-coverage-pairs.csv) · [Report builder](../../../scripts/r48_reports.py)
