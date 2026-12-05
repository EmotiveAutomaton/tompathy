# R41-TP137-intake · Which direct replies have usable award, timing and author records?

**1. Question and prediction.** Which direct replies have usable award, timing and author records? Reproduce the original release counts before extending beyond the matched pilot.

**2. Source and size.** Class P. Winning Arguments, ConvoKit. Award attribution uses the registered affirmative notice and parent-chain rules. 17,497 authors in 3,051 threads.

**3. Registered quantities.**

| Quantity | Count |
| --- | --- |
| directReplies | 53628 |
| eligible | 48669 |
| excluded | 4959 |
| eligibleAwards | 2984 |
| datedAwards | 5897 |
| recipients | 3055 |
| threads | 3051 |

**4. Verdict.** **intake complete.** 48,669 of 53,628 direct replies survived the recorded text, author and timing rules.

**5. Limit.** The 5,897 dated awards cover the release as a whole. The analytic replies contain 2,984 attributed opener awards. Tan et al. (2016) found that early replies in this forum win more often. Prior experiments also found effects of arbitrary first successes.

**6. Withholding and release.** Individual records, texts, identities and fitted personal weights stay with the source. All available group statistics are reportable under DC.

**7. Tables and code.** [TP137-intake.json](../../../docs/exchange/r41/block-05/results/TP137-intake.json) · [w39_week41_awards.py](../../../scripts/w39_week41_awards.py) · [Report builder](../../../scripts/r48_reports.py)
