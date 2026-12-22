# R43-TP237-cal-person-deep · How often did the method recover a known change?

**1. Question and prediction.** How often did the method recover a known change? Describe sensitivity and false calls.

**2. Source and size.** Class P. Wikipedia Talk Corpus via ConvoKit (CC BY-SA 4.0). Simulated or perturbed inputs only. 100 sets per condition unless specified. Fresh draws under amendment JM.

**3. Registered quantities.**

| Spread | Noise | Shift | Sets | Positive | Opposite |
| --- | --- | --- | --- | --- | --- |
| 1 | 1 | 0 | 100 | 4 | 3 |
| 1 | 1 | 1 | 100 | 7 | 1 |
| 1.5 | 1.5 | 0 | 100 | 7 | 3 |
| 1.25 | 1 | 0 | 100 | 100 | 0 |
| 1.5 | 1 | 0 | 100 | 100 | 0 |
| 2 | 1 | 0 | 100 | 100 | 0 |
| 1 | 1.5 | 0 | 100 | 0 | 100 |

**4. Verdict.** **Description.** Expanded check failed. The three null rows gave 18 positives. The larger noise cell is separate. First planted level at 80% recovery was 1.25. Rising recovery test returned False.

**5. Limit.** These are precision checks on made data. They cannot change the original outcome or open a failed gate. The original design and cutoffs apply proportionally to the expanded cells.

**6. Withholding and release.** Individual records, texts, identities and fitted personal weights stay with the source. All available group statistics are reportable under DC.

**7. Tables and code.** [TP237-cal-person-deep.json](../../../docs/exchange/r43/dec21a/results/TP237-cal-person-deep.json) · [REGISTRATION.md](../../../docs/exchange/r43/dec21a/REGISTRATION.md) · [Report builder](../../../scripts/r48_reports.py)
