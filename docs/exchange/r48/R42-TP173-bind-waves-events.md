# R42-TP173-bind-waves-events · Which measured settings does this source supply for the added-skill calibration?

**1. Question and prediction.** Which measured settings does this source supply for the added-skill calibration? Fit the standardized score on log length and signed reader pleasantness. Use the median over scores and adjust the pleasantness weight for measured reader agreement.

**2. Source and size.** Class P. Real World Worry Waves with observed life-event text ratings. 21 score(s). The first binding used 511 complete cases at the median score.

**3. Registered quantities.**

| Outcome | Complete cases in fit | Length coefficient | Pleasantness coefficient |
| --- | --- | --- | --- |
| anger | 511 | -0.00416481 | -0.05215125 |
| anxiety | 511 | -0.02845898 | -0.1719421 |
| desire | 511 | -0.006037848 | 0.0973972 |
| disgust | 511 | -0.01649822 | -0.07101693 |
| domviolence | 511 | 0.01684258 | 0.001302218 |
| fear | 511 | 0.01246082 | -0.1253878 |
| financial | 511 | -0.0001061638 | -0.1114849 |
| gettingbasics | 511 | -0.06843322 | -0.1012733 |
| happiness | 511 | 0.01990892 | 0.1661913 |
| losingjob | 511 | -0.01708293 | 0.001680304 |
| mental_lovedones | 511 | 0.008647548 | -0.1349137 |
| mental_own | 511 | -0.0384645 | -0.1246524 |
| physical_lovedones | 511 | 0.01806248 | -0.1562232 |
| physical_own | 511 | -0.04419174 | -0.122009 |
| relaxation | 511 | -0.01261059 | 0.2040346 |
| sadness | 511 | 0.03091114 | -0.1554257 |
| safety_lovedones | 511 | -0.07017647 | -0.07257319 |
| safety_own | 511 | -0.08571536 | -0.1084183 |
| separatedfamily | 511 | -0.03533388 | -0.121757 |
| socialunrest | 511 | -0.06457927 | 0.009929282 |
| worry | 511 | 0.0125105 | -0.2000121 |

**4. Verdict.** **source bound.** The measured agreement was 0.958424. The signed pleasantness and length weights were -0.110745 and -0.012611. The supplied simulation rejects a negative weight.

**5. Limit.** These coefficients describe the calibration design. A source margin requires a completed simulation at the registered score count. Original held-out comparison and separate agreement sample.

**6. Withholding and release.** Individual records, texts, identities and fitted personal weights stay with the source. All available group statistics are reportable under DC.

**7. Tables and code.** [TP173-bind-waves-events.json](../../../docs/exchange/r42/block-33/results/TP173-bind-waves-events.json) · [w39_week42_topup_shapes.py](../../../scripts/w39_week42_topup_shapes.py) · [R42-TP160-waves.md](../../../docs/exchange/r48/R42-TP160-waves.md) · [Report builder](../../../scripts/r48_reports.py)
