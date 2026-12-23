# R44-TP249-anxiety · Are worry and anxiety texts more mixed than other negative reports?

**1. Question and registration.** Are worry and anxiety texts more mixed than other negative reports? Registered mixture description, with worry used as a stress proxy.

**2. Sample and exclusions.** Real World Worry Waves, three waves. Q37 text vectors and the saved worry scalar. 3,456 long reports. Retain 1,872 observations from 993 writers with a unique leading group and intensity at least 6 of 9. 1,321 anxiety or worry reports. Use 2,000 whole-writer draws.

**3. Calibration.** The switching calibration is a separate instrument. This descriptive transform has no admission threshold.

**4. Result.** **Description.** The entropy difference is positive against sadness and anger but unresolved against fear. The five mean weights in the anxiety group are .229 fear, .168 sadness, .179 rage, .200 seeking and .224 worry proxy.

| Comparator | Reports | Writers | Adjusted entropy difference | Lower | Upper |
| --- | --- | --- | --- | --- | --- |
| anger | 135 | 112 | 0.1285668 | 0.04368587 | 0.2140481 |
| fear | 38 | 38 | -0.02172409 | -0.08484284 | 0.04448063 |
| sadness | 378 | 305 | 0.1105322 | 0.06456985 | 0.159449 |

**5. Competing explanations.** Winning rating, mean negative and positive scores, wave and log length enter the comparison. The aggregate includes vertex distances and all weights. Only 38 reports qualify in the fear arm. ISEAR lacks separate anxiety ratings. Neither Crowd-enVENT labels nor GoEmotions tags replace these matched ratings.

**6. Engine decision.** Keep the mixture descriptive. The softmax scale itself assigns positive weights.

**7. Scope.** These are relative scores on writing from one pandemic panel.

[TP249-anxiety.json](../../../docs/exchange/r44/dec22a/results/TP249-anxiety.json) · [REGISTRATION.md](../../../docs/exchange/r44/dec22a/REGISTRATION.md) · [Report builder](../../../scripts/r48_reports.py)
