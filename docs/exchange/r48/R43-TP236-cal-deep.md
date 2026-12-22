# R43-TP236-cal-deep · How often did the method recover a known change?

**1. Question and prediction.** How often did the method recover a known change? Describe sensitivity and false calls.

**2. Source and size.** Class P. Wikipedia Talk Corpus via ConvoKit (CC BY-SA 4.0). Simulated or perturbed inputs only. 100 sets per condition unless specified. Fresh draws under amendment JM.

**3. Registered quantities.**

| SD | Sets | Positive | Opposite |
| --- | --- | --- | --- |
| 0 | 200 | 9 | 17 |
| 0.1 | 100 | 33 | 0 |
| 0.2 | 100 | 82 | 0 |
| 0.3 | 100 | 100 | 0 |
| 0.5 | 100 | 100 | 0 |

**4. Verdict.** **Description.** Expanded check passed. The null keeps 200 shuffles. First planted level at 80% recovery was 0.2. Rising recovery test returned True.

**5. Limit.** These are precision checks on made data. They cannot change the original outcome or open a failed gate. The original design and cutoffs apply proportionally to the expanded cells.

**6. Withholding and release.** Individual records, texts, identities and fitted personal weights stay with the source. All available group statistics are reportable under DC.

**7. Tables and code.** [TP236-cal-deep.json](../../../docs/exchange/r43/dec21a/results/TP236-cal-deep.json) · [REGISTRATION.md](../../../docs/exchange/r43/dec21a/REGISTRATION.md) · [Report builder](../../../scripts/r48_reports.py)
