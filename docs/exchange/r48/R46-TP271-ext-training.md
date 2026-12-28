# R46-TP271-ext-training · Why did encoder reconstruction fall on the isolated Wikipedia pairs?

**1. Question and registration.** Why did encoder reconstruction fall on the isolated Wikipedia pairs? After observing lower scores on the isolated subset, ask whether the drop persists when both fits predict the same held pairs on a common scale.

**2. Sample and exclusions.** Conversations Gone Awry, Wikipedia. The final layer of each encoder from TP271-atlas predicts differences in 43 frozen model scores between matched openings. No later attacks or human outcomes. 1,714 pairs including 445 with no speaker in another pair. Five original folds and 14 verified forecast files. Room combines five coordinates. Solo combines 38.

**3. Calibration.** Exploratory. Use 2,000 paired resamples stratified by isolation, keeping both stratum sizes. Entries give point estimates with pointwise 95% intervals. Both parent endpoints reproduced and the three contributions summed to the total on every draw. Alignment, pure roster, pure training, scale, zero denominator and flat checks passed. No primary test.

**4. Result.** **Description.** On the same 445 pairs, broader training improved reconstruction of the five room scores by 8.0% to 12.2% of the zero predictor’s squared error across seven encoders. All seven intervals for changing only the test pairs included zero.

| Encoder | Scores | Broader fit B − C | Test pairs A − B | Scale C − D | Total A − D |
| --- | --- | --- | --- | --- | --- |
| MiniLM | room | +0.1224 [+0.1029, +0.1428] | +0.0037 [-0.0147, +0.0242] | +0.0006 [-0.0012, +0.0024] | +0.1267 [+0.1015, +0.1524] |
| MiniLM | solo | +0.1552 [+0.1417, +0.1682] | -0.0069 [-0.0249, +0.0124] | +0.0101 [+0.0055, +0.0164] | +0.1585 [+0.1401, +0.1780] |
| Base | room | +0.0994 [+0.0793, +0.1206] | +0.0051 [-0.0226, +0.0350] | +0.0006 [-0.0016, +0.0029] | +0.1051 [+0.0793, +0.1335] |
| Base | solo | +0.0824 [+0.0717, +0.0927] | +0.0012 [-0.0156, +0.0179] | +0.0055 [+0.0023, +0.0094] | +0.0890 [+0.0726, +0.1052] |
| Qwen | room | +0.0855 [+0.0598, +0.1105] | +0.0278 [-0.0051, +0.0645] | -0.0013 [-0.0039, +0.0014] | +0.1120 [+0.0789, +0.1497] |
| Qwen | solo | +0.0644 [+0.0544, +0.0741] | +0.0014 [-0.0142, +0.0173] | +0.0023 [-0.0002, +0.0054] | +0.0681 [+0.0538, +0.0817] |
| Smol | room | +0.1177 [+0.0921, +0.1454] | +0.0300 [-0.0023, +0.0639] | -0.0006 [-0.0033, +0.0021] | +0.1471 [+0.1141, +0.1847] |
| Smol | solo | +0.0644 [+0.0543, +0.0745] | -0.0000 [-0.0155, +0.0154] | +0.0039 [+0.0014, +0.0069] | +0.0682 [+0.0536, +0.0822] |
| Achievement | room | +0.0797 [+0.0503, +0.1085] | +0.0053 [-0.0274, +0.0435] | -0.0021 [-0.0045, +0.0005] | +0.0829 [+0.0503, +0.1165] |
| Achievement | solo | +0.0533 [+0.0437, +0.0646] | -0.0005 [-0.0149, +0.0143] | +0.0026 [+0.0004, +0.0050] | +0.0555 [+0.0408, +0.0691] |
| Affiliation | room | +0.0811 [+0.0538, +0.1075] | +0.0140 [-0.0207, +0.0538] | -0.0010 [-0.0038, +0.0019] | +0.0941 [+0.0613, +0.1290] |
| Affiliation | solo | +0.0609 [+0.0513, +0.0721] | +0.0000 [-0.0149, +0.0147] | +0.0014 [-0.0005, +0.0036] | +0.0624 [+0.0484, +0.0766] |
| Power | room | +0.0799 [+0.0553, +0.1046] | +0.0088 [-0.0248, +0.0460] | +0.0000 [-0.0027, +0.0029] | +0.0887 [+0.0575, +0.1221] |
| Power | solo | +0.0599 [+0.0503, +0.0700] | -0.0000 [-0.0150, +0.0148] | +0.0021 [-0.0001, +0.0042] | +0.0619 [+0.0473, +0.0768] |

**5. Competing explanations.** All entries are differences in the fraction of squared error removed against predicting zero. A uses all pairs. B scores the same forecasts on isolated pairs. C changes only the fit to training on isolated pairs. D uses the isolated training scale instead of the full training scale. The linked aggregate gives A through D separately.

**6. Engine decision.** Most of the observed gap follows the change of fit. Broader training changed sample size, composition and potentially the regularization chosen. There is no separate estimate of speaker identity.

**7. Scope.** The larger set contains repeated speakers. Pair resampling holds forecasts fixed and does not give uncertainty over training samples. Recovery of model scores gives no independent validation of their meanings.

[TP271-ext-training.json](../../../docs/exchange/r46/dec26a/results/TP271-ext-training.json) · [REGISTRATION.md](../../../docs/exchange/r46/dec26a/REGISTRATION.md) · [GPT_PREFLIGHT_REVIEW.md](../../../docs/exchange/r46/dec26a/GPT_PREFLIGHT_REVIEW.md) · [Report builder](../../../scripts/r48_reports.py)
