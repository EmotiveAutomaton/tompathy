# R42-TP181-Q90-missing · Could missing finish marks reverse the matched Arena comparison?

**1. Question and prediction.** Could missing finish marks reverse the matched Arena comparison? Reproduce the registered length-matched comparison. Hold all observed marks fixed. Bound the share by adding every possible loss or every possible win from incomplete pairs, allowing other incomplete pairs to tie.

**2. Source and size.** Class P. The second Arena draw and Q90 marks. 20,000 battles before the winner, layout and length restrictions.

**3. Registered quantities.**

| Matched before marks | Observed contrasts | Observed wins | Incomplete | Possible extra losses | Possible extra wins | Lower bound | Upper bound |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 1832 | 483 | 366 | 245 | 230 | 235 | 0.513324 | 0.8370474 |

**4. Verdict.** **exploratory.** The complete-case share was 75.78%. Allowing every binary assignment to missing marks puts the matched share between 51.33% and 83.70%.

**5. Limit.** Fixed matched battles only. No population interval. The length exclusions seen in the G63 check motivated this exploratory bound. TP179 retains its original verdict.

**6. Withholding and release.** Individual records, texts, identities and fitted personal weights stay with the source. All available group statistics are reportable under DC.

**7. Tables and code.** [TP181-Q90-missing.json](../../../docs/exchange/r42/block-79/results/TP181-Q90-missing.json) · [DEC15_FOLLOWUPS.md](../../../docs/exchange/r42/DEC15_FOLLOWUPS.md) · [w39_week42_second_votes.py](../../../scripts/w39_week42_second_votes.py) · [R42-TP179-fit.md](../../../docs/exchange/r48/R42-TP179-fit.md) · [R42-TP181-G63-coverage.md](../../../docs/exchange/r48/R42-TP181-G63-coverage.md) · [Report builder](../../../scripts/r48_reports.py)
