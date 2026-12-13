# R42-TP178-build · Does the paired test return exactly zero when it compares a corrected lead with itself?

**1. Question and prediction.** Does the paired test return exactly zero when it compares a corrected lead with itself? Use the same five folds and whole-writer draws for current and next-wave worry. Construct two null conditions, three sizes of next-wave change and a condition with the noisy current score in the baseline. Check the paired difference on identical targets.

**2. Source and size.** Class P. Simulated ratings. Prior Worry Waves estimates supply the source counts, repeated-score correlation and reader agreement. Each simulated panel represents 1,152 writers, three waves, 2,304 adjacent transitions, 6,693 texts and 6,692 usable meter ratings.

**3. Registered quantities.**

| Test writers | Transitions | Whole-writer draws | Draws exactly zero | Current lead | Other lead | Difference | Lower 95% | Upper 95% |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 75 | 150 | 200 | 200 | 0.00895046 | 0.00895046 | 0 | 0 | 0 |

**4. Verdict.** **constructed check passed.** All 200 paired differences were exactly zero. All six simulated conditions reproduced the required panel size. TP178-cal tests the candidate .097484 margin before any comparison on real transitions.

**5. Limit.** Identical inputs check the pairing. False positives and recovery of planted signals require the separate 120-panel calibration. TP163-TP94a supplies agreement .900091 and the original corrected-lead margin. TP94bcde supplies worry repeatability .257462. The simulation treats that repeatability as a proxy for rating reliability.

**6. Withholding and release.** Individual records, texts, identities and fitted personal weights stay with the source. All available group statistics are reportable under DC.

**7. Tables and code.** [TP178-build.json](../../../docs/exchange/r42/block-38/results/TP178-build.json) · [w39_week42_topup_lag.py](../../../scripts/w39_week42_topup_lag.py) · [w39_week42_topup_lag_worlds.py](../../../scripts/w39_week42_topup_lag_worlds.py) · [R42-TP163-TP94a.md](../../../docs/exchange/r48/R42-TP163-TP94a.md) · [Report builder](../../../scripts/r48_reports.py)
