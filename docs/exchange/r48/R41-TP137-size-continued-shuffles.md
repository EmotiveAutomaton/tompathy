# R41-TP137-size-continued-shuffles · How often does the thread-size contrast pass after thread sizes are reassigned?

**1. Question and prediction.** How often does the thread-size contrast pass after thread sizes are reassigned? Run another 200 permutations for a comparison that passed 10 to 20 of its first 200 shuffles.

**2. Source and size.** Class P. ConvoKit Winning Arguments, eligible direct replies. 17,497 writers and 48,669 texts.

**3. Registered quantities.**

| Observed effect | 95% lower | 95% upper | First passes / 200 | Further passes / 200 | Combined passes / 400 |
| --- | --- | --- | --- | --- | --- |
| 0.061518 | -0.1389018 | 0.2549062 | 10 | 4 | 14 |

**4. Verdict.** **additional shuffle control.** The first batch passed 10/200 times and the second passed 4/200. Across both, 14/400 passed.

**5. Limit.** The registered history margin was .024. The interval for the observed size difference includes zero. Thread sizes are shuffled across threads. The observed comparison and its original interval remain fixed. Tan et al. (2016) found a strong entry-order association in the same forum.

**6. Withholding and release.** Individual records, texts, identities and fitted personal weights stay with the source. All available group statistics are reportable under DC.

**7. Tables and code.** [TP137-size-continued-shuffles.json](../../../docs/exchange/r41/block-66/results/TP137-size-continued-shuffles.json) · [w39_week41_awards.py](../../../scripts/w39_week41_awards.py) · [Report builder](../../../scripts/r48_reports.py)
