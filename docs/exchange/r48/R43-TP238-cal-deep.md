# R43-TP238-cal-deep · Does the method mistake smooth drift for switching?

**1. Question and prediction.** Does the method mistake smooth drift for switching? Describe sensitivity and false calls.

**2. Source and size.** Class P. Synthetic sequences from the development length and gap distribution. Wikipedia Talk Corpus via ConvoKit (CC BY-SA 4.0). 100 sets per condition unless specified. Fresh draws under amendment JM.

**3. Registered quantities.**

| World | Stay | Gap in SD | Sets | Positive calls |
| --- | --- | --- | --- | --- |
| Fitted A1 | 0 | 0 | 100 | 0 |
| Smooth | 0 | 0 | 100 | 100 |
| Two states | 0.9 | 0.5 | 100 | 0 |
| Two states | 0.9 | 1 | 100 | 100 |
| Two states | 0.9 | 1.5 | 100 | 100 |
| Two states | 0.97 | 0.5 | 100 | 97 |
| Two states | 0.97 | 1 | 100 | 100 |
| Two states | 0.97 | 1.5 | 100 | 100 |
| Three states | 0.9 | 0.5 | 100 | 0 |
| Three states | 0.9 | 1 | 100 | 100 |
| Three states | 0.9 | 1.5 | 100 | 100 |
| Three states | 0.97 | 0.5 | 100 | 20 |
| Three states | 0.97 | 1 | 100 | 100 |
| Three states | 0.97 | 1.5 | 100 | 100 |

**4. Verdict.** **Description.** Expanded check failed. Across 200 null sets, 100 called modes. In order the first doses at 80 calls or more were 1, 0.5, 1, 1.

**5. Limit.** These are precision checks on made data. They cannot change the original outcome or open a failed gate. The original design and cutoffs apply proportionally to the expanded cells.

**6. Withholding and release.** Individual records, texts, identities and fitted personal weights stay with the source. All available group statistics are reportable under DC.

**7. Tables and code.** [TP238-cal-deep.json](../../../docs/exchange/r43/dec21a/results/TP238-cal-deep.json) · [REGISTRATION.md](../../../docs/exchange/r43/dec21a/REGISTRATION.md) · [Report builder](../../../scripts/r48_reports.py)
