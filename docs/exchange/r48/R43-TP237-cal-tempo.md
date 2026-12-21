# R43-TP237-cal-tempo · Does the tempo comparison recover shorter sentences?

**1. Question and prediction.** Does the tempo comparison recover shorter sentences? Description only.

**2. Source and size.** Class P. Wikipedia Talk Corpus via ConvoKit, CC BY-SA 4.0. Q33, Q80, Q81 and Q93 on Spark. 2,000 paired writer draws per set. The two halves also have to agree.

**3. Registered quantities.**

| Change | Sets | Met | Against | Unavailable |
| --- | --- | --- | --- | --- |
| shuffle | 20 | 1 | 1 | 0 |
| style | 20 | 2 | 0 | 0 |
| 0.25 | 20 | 0 | 20 | 0 |
| 0.5 | 20 | 0 | 0 | 0 |
| 1 | 20 | 20 | 0 | 0 |
| 2 | 20 | 20 | 0 | 0 |

**4. Verdict.** **Calibration passed.** Three false calls in 40 null sets. Recovery reached 16 of 20 first at one word. Planted changes lower the observed sentences. The background association remains.

**5. Limit.** An unpleasant reply is a model rating. The speaker chooses whom to answer. Matching length does not match tone. One editor community, seven days. TP208 and TP236 used high-RAGE triples. Neither measured unrestricted incidents or the present tempo contrast.

**6. Withholding and release.** Individual records, texts, identities and fitted personal weights stay with the source. All available group statistics are reportable under DC.

**7. Tables and code.** [TP237-cal-tempo.json](../../../docs/exchange/r43/dec21a/results/TP237-cal-tempo.json) · [REGISTRATION.md](../../../docs/exchange/r43/dec21a/REGISTRATION.md) · [Report builder](../../../scripts/r48_reports.py)
