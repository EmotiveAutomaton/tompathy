# R42-TP162-gate · Which Arena answer marks qualify for the vote comparison?

**1. Question and prediction.** Which Arena answer marks qualify for the vote comparison? A primary mark needs κ ≥ .60 and at least 30 positive labels from each reader. Warmth is a covariate only if it qualifies.

**2. Source and size.** Class P. The original hash-selected blind LMArena panel, with the Round 42 six-field questions. 300 battles, 600 answer sides, 465 common valid sides. Each reader lacked 135 answers. The source does not supply a person count.

**3. Registered quantities.**

| Field | Use | Earlier κ | Current κ | B yes | W yes | B no/W no | B no/W yes | B yes/W no | B yes/W yes | Meets numeric criteria |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| compliment | primary | 0.4908 | 0.609691 | 10 | 19 | 445 | 10 | 1 | 9 | False |
| says_right | primary | 0.1891 | 0.4137536 | 14 | 45 | 419 | 32 | 1 | 13 | False |
| says_wrong | descriptive | unavailable | 0.4515216 | 21 | 17 | 436 | 8 | 12 | 9 | False |
| finished | primary | 0.2673 | 0.6771468 | 344 | 375 | 79 | 42 | 11 | 333 | True |
| asks_back | descriptive | unavailable | 0.8429673 | 43 | 41 | 417 | 5 | 7 | 36 | True |
| warm | covariate | 0.6827 | 0.3743513 | 151 | 48 | 313 | 1 | 104 | 47 | False |

**4. Verdict.** **finished qualified.** Only finished qualified among the three primary fields (κ .6771; 344 and 375 positive labels). Compliment missed the positive-count floor; says_right missed both criteria. Warmth missed .60. Asks_back cleared both numeric criteria in its descriptive role.

**5. Limit.** Agreement opens the finished-answer analysis. The next study compares the mark with actual votes. The flattery analysis closes at this gate. Sharma et al. (2023, revised 2025) studied model agreement with users. Round 41 supplied the earlier comparable marks and their kappas.

**6. Withholding and release.** Individual records, texts, identities and fitted personal weights stay with the source. All available group statistics are reportable under DC.

**7. Tables and code.** [TP162-gate.json](../../../docs/exchange/r42/block-03/results/TP162-gate.json) · [w39_week42_cards.py](../../../scripts/w39_week42_cards.py) · [Report builder](../../../scripts/r48_reports.py)
