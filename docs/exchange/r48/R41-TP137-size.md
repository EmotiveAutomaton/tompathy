# R41-TP137-size · Did larger threads amplify the association between prior awards and winning?

**1. Question and prediction.** Did larger threads amplify the association between prior awards and winning? Compare logistic past-minus-future slopes in small and large threads.

**2. Source and size.** Class P. Winning Arguments, ConvoKit. Award attribution uses the registered affirmative notice and parent-chain rules. 48,669 replies from 17,497 authors. The thread-size cut was 13 direct replies.

**3. Registered quantities.**

| Group | Log-odds contrast | 95% lower | 95% upper |
| --- | --- | --- | --- |
| Small | -0.04942555 | -0.1825795 | 0.09166731 |
| Large | 0.01209245 | -0.1355432 | 0.1587671 |
| Large minus small | 0.061518 | -0.1389018 | 0.2549062 |

**4. Verdict.** **undecided.** The difference was 0.06152 [−0.13890, 0.25491], with 10 of 200 shuffle passes.

**5. Limit.** The explicit history call uses 0.024. Its size-specific made-world benchmark is 0.451, above the whole observed interval. Practice can produce the same sign. Tan et al. (2016) found a strong entry-order association in the same forum.

**6. Withholding and release.** Individual records, texts, identities and fitted personal weights stay with the source. All available group statistics are reportable under DC.

**7. Tables and code.** [TP137-size.json](../../../docs/exchange/r41/block-06/results/TP137-size.json) · [w39_week41_awards.py](../../../scripts/w39_week41_awards.py) · [Report builder](../../../scripts/r48_reports.py)
