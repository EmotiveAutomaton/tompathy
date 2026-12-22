# R43-TP237-cal-tempo-deep · How often did the method recover a known change?

**1. Question and prediction.** How often did the method recover a known change? Describe sensitivity and false calls.

**2. Source and size.** Class P. Wikipedia Talk Corpus via ConvoKit (CC BY-SA 4.0). Simulated or perturbed inputs only. 100 sets per condition unless specified. Fresh draws under amendment JM.

**3. Registered quantities.**

| Cell | Sets | Positive | Opposite | Unable |
| --- | --- | --- | --- | --- |
| shuffle | 100 | 1 | 1 | 0 |
| style | 100 | 4 | 1 | 0 |
| 0.25 | 100 | 0 | 100 | 0 |
| 0.5 | 100 | 0 | 0 | 0 |
| 1 | 100 | 100 | 0 | 0 |
| 2 | 100 | 100 | 0 | 0 |

**4. Verdict.** **Description.** Expanded check passed. The null rows gave 5 positives. The planted shifts subtract from observed lengths. First planted level at 80% recovery was 1. Rising recovery test returned True.

**5. Limit.** These are precision checks on made data. They cannot change the original outcome or open a failed gate. The original design and cutoffs apply proportionally to the expanded cells.

**6. Withholding and release.** Individual records, texts, identities and fitted personal weights stay with the source. All available group statistics are reportable under DC.

**7. Tables and code.** [TP237-cal-tempo-deep.json](../../../docs/exchange/r43/dec21a/results/TP237-cal-tempo-deep.json) · [REGISTRATION.md](../../../docs/exchange/r43/dec21a/REGISTRATION.md) · [Report builder](../../../scripts/r48_reports.py)
