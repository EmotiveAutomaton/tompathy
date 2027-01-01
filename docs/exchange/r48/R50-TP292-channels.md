# R50-TP292-channels · Do additional directions improve recognition of the elicited vocal categories?

**1. Question and registration.** Do additional directions improve recognition of the elicited vocal categories? The larger chart should improve surprise and pain classification on unseen speakers if its additional directions represent those labels.

**2. Sample and exclusions.** SUBESCO, VIVAE and RAVDESS speech. Compare elicitation labels with the same two fixed maps on the original test folds. 9,521 distinct recordings across 55 speakers. VIVAE has no separate relief label in this projection. Pleasure is kept separate.

**3. Calibration.** Fit equal-actor-weighted logistic probes on mean and peak assignments. Hold speakers out and cross scripts where present. Use 2,000 whole-speaker draws, without multiple-comparison claims.

**4. Result.** **Description.** Both RAVDESS estimates favor thirteen with intervals spanning zero. SUBESCO surprise has no clear gain. VIVAE pain and pleasure log losses increased under thirteen.

| Collection | Elicitation | Positive / total | Actors | AUC 10 / 13 | Loss 10 / 13 | Loss reduction [95%] |
| --- | --- | --- | --- | --- | --- | --- |
| VIVAE | pain | 185/1085 | 11 | 0.5284 / 0.4905 | 0.46913 / 0.48468 | -0.015549 [-0.027803, -0.002701] |
| VIVAE | pleasure | 202/1085 | 11 | 0.5257 / 0.5074 | 0.49972 / 0.52404 | -0.024324 [-0.044884, -0.003503] |
| VIVAE | relief | unavailable | — | — | — | — |
| SUBESCO | surprise | 1000/6996 | 20 | 0.6361 / 0.6329 | 0.39830 / 0.40211 | -0.003815 [-0.011922, +0.003608] |
| RAVDESS speech | calm | 192/1440 | 24 | 0.6812 / 0.7299 | 0.38090 / 0.36126 | +0.019635 [-0.017136, +0.053255] |
| RAVDESS speech | surprise | 192/1440 | 24 | 0.7274 / 0.7954 | 0.35963 / 0.32923 | +0.030401 [-0.002027, +0.062380] |

**5. Competing explanations.** The larger map can improve density fit without providing more useful features for these elicitation categories. Its probe also has more coefficients.

**6. Engine decision.** Keep continuous coordinates anonymous. Withhold a relief comparison where that label is absent.

**7. Scope.** Recognition of acted sounds does not establish a felt state or a one-to-one mapping between a category and a direction.

[TP292-channels.json](../../../docs/exchange/r50/jan01a/results/TP292-channels.json) · [REGISTRATION.md](../../../docs/exchange/r50/jan01a/REGISTRATION.md) · [SPEECH_SELECTION.md](../../../docs/exchange/r50/jan01a/SPEECH_SELECTION.md) · [STAGE0_QUALIFICATION.md](../../../docs/exchange/r50/jan01a/STAGE0_QUALIFICATION.md) · [SPEECH_DIAGNOSTICS.md](../../../docs/exchange/r50/jan01a/SPEECH_DIAGNOSTICS.md) · [Report builder](../../../scripts/r48_reports.py)
