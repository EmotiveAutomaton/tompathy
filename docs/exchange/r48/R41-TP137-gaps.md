# R41-TP137-gaps · Did authors receive a second award sooner after their first?

**1. Question and prediction.** Did authors receive a second award sooner after their first? The initial change must exceed its shuffled reference. A miss bounds an effect near a doubling of award odds.

**2. Source and size.** Class P. Winning Arguments, ConvoKit. Award attribution uses the registered affirmative notice and parent-chain rules. 395 authors with two awards and 188 with three. The analytic table contains 48,669 replies.

**3. Registered quantities.**

| Comparison | Estimate | 95% lower | 95% upper | Shuffle passes / 200 |
| --- | --- | --- | --- | --- |
| First to second | 0.01265823 | -0.07848101 | 0.1088608 | 2 |
| Subsequent jump | -0.02457581 | -0.2012073 | 0.1517093 | 7 |
| Adjusted for words | 0.03549367 | -0.05362532 | 0.1251418 | 5 |

**4. Verdict.** **missed.** The initial wait contrast was 0.01266 [−0.07848, 0.10886], below the 0.177 margin. Two of 200 shuffles passed.

**5. Limit.** The three-award comparison is descriptive with 188 people. Effort and awards before the observation window can alter the observed waits. Tan et al. (2016) found that early replies in this forum win more often. Prior experiments also found effects of arbitrary first successes.

**6. Withholding and release.** Individual records, texts, identities and fitted personal weights stay with the source. All available group statistics are reportable under DC.

**7. Tables and code.** [TP137-gaps.json](../../../docs/exchange/r41/block-05/results/TP137-gaps.json) · [w39_week41_awards.py](../../../scripts/w39_week41_awards.py) · [Report builder](../../../scripts/r48_reports.py)
