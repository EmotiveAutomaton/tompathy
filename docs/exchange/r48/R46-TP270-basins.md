# R46-TP270-basins · Does a mixture better predict acoustic features from held-out actors?

**1. Question and registration.** Does a mixture better predict acoustic features from held-out actors? Positive held-out log density differences favor the mixture. The wider range of 6 to 24 components describes stability only.

**2. Sample and exclusions.** CREMA-D and RAVDESS. Within each actor, center the combined WavLM and acoustic summaries. Use all speech and song together for RAVDESS. The other collections lack this repeated-actor design. 7,404 clips from 91 CREMA-D actors and 2,452 from 24 RAVDESS actors. Five outer folds held out actors separately in each collection.

**3. Calibration.** The constructed count checks recovered within one in 190 of 200 and 954 of 1,000 trials. Voice sensitivity missed in both runs. Choose among 8 to 18 components by equal-actor validation gain, breaking ties by stability and then smaller count. Match centers by cosine. Use 2,000 draws of actor means.

**4. Result.** **Description.** Mean test gain per actor with 95% intervals was CREMA-D +2.23194 [+2.11195, +2.35823] nats with 18, 18, 18, 18, 18 components across folds. RAVDESS +0.36771 [+0.25465, +0.49960] nats with 12, 17, 15, 18, 18 components across folds.

| Source | Components | Folds selected | Mean validation gain in nats | Mean matched cosine |
| --- | --- | --- | --- | --- |
| CREMA-D | 6 | 0 | +0.78014 | 0.91520 |
| CREMA-D | 7 | 0 | +0.96403 | 0.92729 |
| CREMA-D | 8 | 0 | +1.16081 | 0.90794 |
| CREMA-D | 9 | 0 | +1.34675 | 0.97236 |
| CREMA-D | 10 | 0 | +1.46032 | 0.90991 |
| CREMA-D | 11 | 0 | +1.58966 | 0.90607 |
| CREMA-D | 12 | 0 | +1.73124 | 0.95191 |
| CREMA-D | 13 | 0 | +1.91659 | 0.94659 |
| CREMA-D | 14 | 0 | +2.07098 | 0.98933 |
| CREMA-D | 15 | 0 | +2.12344 | 0.95011 |
| CREMA-D | 16 | 0 | +2.15822 | 0.93885 |
| CREMA-D | 17 | 0 | +2.18999 | 0.91307 |
| CREMA-D | 18 | 5 | +2.23130 | 0.87472 |
| CREMA-D | 19 | 0 | +2.25598 | 0.86425 |
| CREMA-D | 20 | 0 | +2.27706 | 0.86189 |
| CREMA-D | 21 | 0 | +2.30952 | 0.86112 |
| CREMA-D | 22 | 0 | +2.34973 | 0.85595 |
| CREMA-D | 23 | 0 | +2.37800 | 0.85146 |
| CREMA-D | 24 | 0 | +2.40399 | 0.85612 |
| RAVDESS | 6 | 0 | +0.21555 | 0.69550 |
| RAVDESS | 7 | 0 | +0.16880 | 0.67583 |
| RAVDESS | 8 | 0 | +0.16205 | 0.72876 |
| RAVDESS | 9 | 0 | +0.23917 | 0.72248 |
| RAVDESS | 10 | 0 | +0.26058 | 0.73006 |
| RAVDESS | 11 | 0 | +0.29383 | 0.73528 |
| RAVDESS | 12 | 1 | +0.30869 | 0.72001 |
| RAVDESS | 13 | 0 | +0.33492 | 0.71441 |
| RAVDESS | 14 | 0 | +0.32482 | 0.71237 |
| RAVDESS | 15 | 1 | +0.34335 | 0.71384 |
| RAVDESS | 16 | 0 | +0.37329 | 0.72409 |
| RAVDESS | 17 | 1 | +0.39647 | 0.71835 |
| RAVDESS | 18 | 2 | +0.40312 | 0.72240 |
| RAVDESS | 19 | 0 | +0.39638 | 0.72880 |
| RAVDESS | 20 | 0 | +0.38679 | 0.73069 |
| RAVDESS | 21 | 0 | +0.40675 | 0.72592 |
| RAVDESS | 22 | 0 | +0.41121 | 0.73717 |
| RAVDESS | 23 | 0 | +0.42463 | 0.74191 |
| RAVDESS | 24 | 0 | +0.43406 | 0.73626 |

**5. Competing explanations.** The baseline is a single continuous Student distribution in the same ten training coordinates. The table averages validation gains and split stability across folds. It contains no test-based choice of the number of components.

**6. Engine decision.** Retain the separate density comparisons. No joint voice result or estimated number of psychological states follows.

**7. Scope.** Every CREMA-D fold chose the upper limit of 18. Mean validation gain rose further at 24, leaving the count unresolved. Acted speech and song can reflect the recording task. Offline centering uses other clips from the same actor. The intervals hold forecasts fixed and omit refitting uncertainty.

[TP270-basins.json](../../../docs/exchange/r46/dec26a/results/TP270-basins.json) · [REGISTRATION.md](../../../docs/exchange/r46/dec26a/REGISTRATION.md) · [GPT_PREFLIGHT_REVIEW.md](../../../docs/exchange/r46/dec26a/GPT_PREFLIGHT_REVIEW.md) · [Report builder](../../../scripts/r48_reports.py)
