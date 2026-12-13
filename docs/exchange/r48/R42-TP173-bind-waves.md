# R42-TP173-bind-waves · Which measured settings does this source supply for the added-skill calibration?

**1. Question and prediction.** Which measured settings does this source supply for the added-skill calibration? Fit the standardized score on log length and signed reader pleasantness. Use the median over scores and adjust the pleasantness weight for measured reader agreement.

**2. Source and size.** Class P. Real World Worry Waves narrative ratings. 9 score(s). The first binding used 1,152 complete cases at the median score.

**3. Registered quantities.**

| Outcome | Complete cases in fit | Length coefficient | Pleasantness coefficient |
| --- | --- | --- | --- |
| anger | 1152 | 0.03545962 | -0.4764506 |
| anxiety | 1152 | -0.01551246 | -0.4933506 |
| desire | 1152 | 0.04060113 | 0.2401333 |
| disgust | 1152 | 0.002206971 | -0.4422752 |
| fear | 1152 | 0.005271134 | -0.4681757 |
| happiness | 1152 | -0.001429015 | 0.384729 |
| relaxation | 1152 | -0.04085289 | 0.4938572 |
| sadness | 1152 | 0.04584143 | -0.478286 |
| worry | 1152 | 0.003071129 | -0.4850277 |

**4. Verdict.** **source bound.** The measured agreement was 0.913403. The signed pleasantness and length weights were -0.489866 and 0.003071. The supplied simulation rejects a negative weight.

**5. Limit.** These coefficients describe the calibration design. A source margin requires a completed simulation at the registered score count. Original held-out comparison and separate agreement sample.

**6. Withholding and release.** Individual records, texts, identities and fitted personal weights stay with the source. All available group statistics are reportable under DC.

**7. Tables and code.** [TP173-bind-waves.json](../../../docs/exchange/r42/block-33/results/TP173-bind-waves.json) · [w39_week42_topup_shapes.py](../../../scripts/w39_week42_topup_shapes.py) · [R42-TP163-TP94a.md](../../../docs/exchange/r48/R42-TP163-TP94a.md) · [Report builder](../../../scripts/r48_reports.py)
