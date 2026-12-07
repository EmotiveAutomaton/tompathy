# R41-TP151-stranger-shuffles · How often does the writing-history comparison pass in a second batch of author shuffles?

**1. Question and prediction.** How often does the writing-history comparison pass in a second batch of author shuffles? Run another 200 shuffles when the first 200 produced between 10 and 20 passes.

**2. Source and size.** Class P. Stanford CoAuthor, original last-third held-out suggestion decisions. 53 eligible writers and 6,079 held-out decisions.

**3. Registered quantities.**

| Permutation batch | Passes | Shuffles |
| --- | --- | --- |
| original | 11 | 200 |
| second | 10 | 200 |
| combined | 21 | 400 |

**4. Verdict.** **original comparison retained.** The second batch passed 10/200 times. Together the batches passed 21/400 times, below the one-tenth cutoff.

**5. Limit.** Additional permutations use the same 53 writers and the original fitted smoothing. They assess the shuffled comparison, not replication in new writers. This is a history of accepting or editing suggestions in a writing task.

**6. Withholding and release.** Individual records, texts, identities and fitted personal weights stay with the source. All available group statistics are reportable under DC.

**7. Tables and code.** [TP151-stranger-shuffles.json](../../../docs/exchange/r41/block-60/results/TP151-stranger-shuffles.json) · [w39_week41_choice.py](../../../scripts/w39_week41_choice.py) · [Report builder](../../../scripts/r48_reports.py)
