# R43-TP241-cal-deep · How often did the method recover a known change?

**1. Question and prediction.** How often did the method recover a known change? Describe sensitivity and false calls.

**2. Source and size.** Class P. Made directions over real orders in 396 annotated CaSiNo dialogues. Chawla and colleagues, CC BY 4.0. 100 sets per condition unless specified. Fresh draws under amendment JM.

**3. Registered quantities.**

| Strength | Sets | Above 1/6 | Mean accuracy |
| --- | --- | --- | --- |
| 0 | 100 | 6 | 0.165884 |
| 0.1 | 100 | 14 | 0.177588 |
| 0.2 | 100 | 80 | 0.209293 |
| 0.4 | 100 | 100 | 0.312727 |

**4. Verdict.** **Description.** Expanded check passed. Noise gave 6 positives in 100. Recovery at the first 80% level was at strength 0.2. Five dialogue folds.

**5. Limit.** These are precision checks on made data. They cannot change the original outcome or open a failed gate. The original design and cutoffs apply proportionally to the expanded cells.

**6. Withholding and release.** Individual records, texts, identities and fitted personal weights stay with the source. All available group statistics are reportable under DC.

**7. Tables and code.** [TP241-cal-deep.json](../../../docs/exchange/r43/dec21a/results/TP241-cal-deep.json) · [REGISTRATION.md](../../../docs/exchange/r43/dec21a/REGISTRATION.md) · [Report builder](../../../scripts/r48_reports.py)
