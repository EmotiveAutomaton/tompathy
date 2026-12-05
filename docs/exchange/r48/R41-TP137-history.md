# R41-TP137-history · Did earlier awards predict winning more strongly than later awards?

**1. Question and prediction.** Did earlier awards predict winning more strongly than later awards? Compare earlier and later counts while holding reply rank, length and thread size.

**2. Source and size.** Class P. Winning Arguments, ConvoKit. Award attribution uses the registered affirmative notice and parent-chain rules. 17,497 authors and 48,669 replies.

**3. Registered quantities.**

| Statistic | Estimate | 95% lower | 95% upper | Shuffle passes / 200 |
| --- | --- | --- | --- | --- |
| Earlier minus later | -0.003069735 | -0.01035372 | 0.004954842 | 4 |
| Earlier only | 0.01290397 | 0.006316331 | 0.01884031 | 200 |

**4. Verdict.** **descriptive.** The adjusted contrast was −0.00307 [−0.01035, 0.00495]. Four of 200 shuffles passed. The earlier-only check passed on all 200 shuffles.

**5. Limit.** The registered margin was 0.024. Practice alone produced a positive history effect in the made worlds. Tan et al. (2016) found that early replies in this forum win more often. Prior experiments also found effects of arbitrary first successes.

**6. Withholding and release.** Individual records, texts, identities and fitted personal weights stay with the source. All available group statistics are reportable under DC.

**7. Tables and code.** [TP137-history.json](../../../docs/exchange/r41/block-05/results/TP137-history.json) · [w39_week41_awards.py](../../../scripts/w39_week41_awards.py) · [Report builder](../../../scripts/r48_reports.py)
