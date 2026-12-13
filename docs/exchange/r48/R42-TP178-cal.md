# R42-TP178-cal · Can the paired comparison distinguish a future signal from denoising or stable differences between writers?

**1. Question and prediction.** Can the paired comparison distinguish a future signal from denoising or stable differences between writers? Count a positive result when the lower paired interval exceeds zero and the point estimate reaches .097484. Require fewer than two positives in each null cell and at least sixteen at one planted size.

**2. Source and size.** Class P. Simulated panels matched to the counts, agreement and worry repeatability in Real World Worry Waves. Six conditions of 20 panels. Each represents 1,152 writers, three waves and 2,304 adjacent transitions. Two thousand paired writer draws per panel.

**3. Registered quantities.**

| Condition | Panels | Positive at margin | Interval below zero | Median change in corrected lead |
| --- | --- | --- | --- | --- |
| cleaner | 20 | 0 | 2 | -5.618335e-05 |
| stable | 20 | 0 | 0 | 0.001395477 |
| forward-0.1 | 20 | 0 | 0 | 0.06580319 |
| forward-0.2 | 20 | 20 | 0 | 0.1253464 |
| forward-0.3 | 20 | 20 | 0 | 0.1981696 |
| current-score | 20 | 0 | 12 | -0.1921645 |

**4. Verdict.** **calibration passed.** The two nulls each gave 0/20 positives. Recovery was 0/20 at .10, 20/20 at .20 and 20/20 at .30. The smallest detected planted coefficient was .20. The real comparison qualified to run.

**5. Limit.** The .20 coefficient multiplies the next-wave innovation in the generator. The .097484 threshold is in corrected rank correlation. The conditional cell assumes the repeated-score correlation measures reliability. TP178-build fixed the conditions. The .097484 candidate came from the original Worry Waves level comparison. The panel seeds use 178, condition and replicate. The paired draw seed is 178000 plus the zero-based panel index.

**6. Withholding and release.** Individual records, texts, identities and fitted personal weights stay with the source. All available group statistics are reportable under DC.

**7. Tables and code.** [TP178-cal.json](../../../docs/exchange/r42/block-38/results/TP178-cal.json) · [w39_week42_topup_lag_worlds.py](../../../scripts/w39_week42_topup_lag_worlds.py) · [w39_week42_topup_lag.py](../../../scripts/w39_week42_topup_lag.py) · [R42-TP178-build.md](../../../docs/exchange/r48/R42-TP178-build.md) · [Report builder](../../../scripts/r48_reports.py)
