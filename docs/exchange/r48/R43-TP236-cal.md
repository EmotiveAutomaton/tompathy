# R43-TP236-cal · Can the reply regression detect a planted reduction?

**1. Question and prediction.** Can the reply regression detect a planted reduction? Recovery rises with the imposed reduction.

**2. Source and size.** Class P. Wikipedia Talk Corpus via ConvoKit, CC BY-SA 4.0. Q33, Q80, Q81 and Q93 on Spark. 640 pleasant triples from 429 writers. Shuffle same-sender status among triples. Use 2,000 whole-writer draws per set at .05 alone.

**3. Registered quantities.**

| Planted reduction in SD | Sets | Met | Against |
| --- | --- | --- | --- |
| 0 | 200 | 8 | 9 |
| 0.1 | 20 | 5 | 0 |
| 0.2 | 20 | 13 | 0 |
| 0.3 | 20 | 20 | 0 |
| 0.5 | 20 | 20 | 0 |

**4. Verdict.** **Calibration passed.** Eight false passes among 200 nulls. Recovery rises and first reaches 16 of 20 at 0.3 standard deviations.

**5. Limit.** The checks measure sensitivity to an imposed shift. The packet anticipated about a quarter of a standard deviation.

**6. Withholding and release.** Individual records, texts, identities and fitted personal weights stay with the source. All available group statistics are reportable under DC.

**7. Tables and code.** [TP236-cal.json](../../../docs/exchange/r43/dec21a/results/TP236-cal.json) · [REGISTRATION.md](../../../docs/exchange/r43/dec21a/REGISTRATION.md) · [Report builder](../../../scripts/r48_reports.py)
