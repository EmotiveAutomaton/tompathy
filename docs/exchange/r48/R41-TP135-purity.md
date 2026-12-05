# R41-TP135-purity · Does a writing burst stay on one topic more often than expected?

**1. Question and prediction.** Does a writing burst stay on one topic more often than expected? Observed topic purity should exceed a shuffled reference matched on the registered strata.

**2. Source and size.** Class P. Stanford CoAuthor collaboration logs and original word-level pause labels. 594,206 words in 1,399 labelled sessions. The primary comparison used 11,363 bursts from 59 writers.

**3. Registered quantities.**

| Pause threshold (s) | Burst purity | Shuffled purity | Excess | 95% lower | 95% upper | Bursts | Writers | Passes / 200 shuffled |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 1.0 | 0.96128 | 0.9661353 | -0.004855284 | -0.00779121 | -0.002737462 | 11363 | 59 | 0 |
| 2.0 | 0.96128 | 0.9661353 | -0.004855284 | -0.00779121 | -0.002737462 | 11363 | 59 | 0 |
| 5.0 | 0.96128 | 0.9661353 | -0.004855284 | -0.00779121 | -0.002737462 | 11363 | 59 | 0 |

**4. Verdict.** **descriptive.** Observed purity was .96128 versus .96614 after shuffling. Excess was −.00486 [−.00779, −.00274].

**5. Limit.** The registered minimum is 300 people. These results describe the observed writers. Pauses can also reflect planning what to write next. Medimorec and Risko (2017) found that pause effects vary with location in a composition.

**6. Withholding and release.** Individual records, texts, identities and fitted personal weights stay with the source. All available group statistics are reportable under DC.

**7. Tables and code.** [TP135-purity.json](../../../docs/exchange/r41/block-16/results/TP135-purity.json) · [w39_week41_bursts.py](../../../scripts/w39_week41_bursts.py) · [Report builder](../../../scripts/r48_reports.py)
