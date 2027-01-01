# R50-TP293-distill · How precisely do words recover a continuous speech trajectory?

**1. Question and registration.** How precisely do words recover a continuous speech trajectory? Both resolutions should beat duration-matched stranger assignments for KL and cosine with positive lower bounds and matched p at most .005.

**2. Sample and exclusions.** Seamless Interaction aligned transcripts and anonymous speech assignments. Compare training mean, frozen Glass38 and MiniLM text projection, in that order. 12,444 utterances in 27 connected components across five folds. No transcript exceeded the 512-position limit. All 200 duration-matched schedules remained within fold.

**3. Calibration.** Hold out connected speakers. Symmetrize paired swaps, add one to the count and denominator, and resample 2,000 whole components. Lower KL and mean squared error are better. Higher cosine is better.

**4. Result.** **Missed.** At ten directions both matched p values were .004975. At thirteen the KL value was .014925, above .005. Text beat Glass38 on both fidelity metrics but its KL loss exceeded the training mean at both sizes.

| Size | Metric | Mean / Glass38 / text | Matched gain [95%] | Equal group gain [95%] | Matched p |
| --- | --- | --- | --- | --- | --- |
| 10 | KL reduction | 0.1108870 / 0.1176356 / 0.1129490 | +0.0017678 [+0.0011719, +0.0024066] | +0.0016270 [+0.0009441, +0.0022812] | 0.0049751 |
| 10 | Cosine gain | 0.9161500 / 0.9098674 / 0.9140686 | +0.0013204 [+0.0009431, +0.0017074] | +0.0013144 [+0.0007844, +0.0018227] | 0.0049751 |
| 10 | Switch MSE | 0.0588978 / 0.0558920 / 0.0538929 | — | — | — |
| 13 | KL reduction | 0.1193482 / 0.1264763 / 0.1210959 | +0.0010013 [+0.0000405, +0.0020247] | +0.0009519 [+0.0004417, +0.0014472] | 0.0149254 |
| 13 | Cosine gain | 0.9083220 / 0.9017053 / 0.9065551 | +0.0007462 [+0.0001189, +0.0014207] | +0.0006549 [+0.0002963, +0.0010223] | 0.0049751 |
| 13 | Switch MSE | 0.0582512 / 0.0546273 / 0.0522786 | — | — | — |

**5. Competing explanations.** Small paired gains can coexist with worse absolute calibration. The switching predictor reduced squared error against both controls at both sizes. The 13-direction KL bootstrap p was .036982 and its lower bound barely positive.

**6. Engine decision.** Withhold both projections from C2. Keep the individual favorable comparisons alongside the combined miss. No weights were exported.

**7. Scope.** These matched controls are structured schedules. They do not support a claim about a person’s feelings. Switching measures uncertainty in the trajectory only.

[TP293-distill.json](../../../docs/exchange/r50/jan01a/results/TP293-distill.json) · [REGISTRATION.md](../../../docs/exchange/r50/jan01a/REGISTRATION.md) · [SPEECH_SELECTION.md](../../../docs/exchange/r50/jan01a/SPEECH_SELECTION.md) · [STAGE0_QUALIFICATION.md](../../../docs/exchange/r50/jan01a/STAGE0_QUALIFICATION.md) · [TP293_ESTIMAND.md](../../../docs/exchange/r50/jan01a/TP293_ESTIMAND.md) · [DUAL_CLOCK.md](../../../docs/exchange/r50/jan01a/DUAL_CLOCK.md) · [PARTNER_SCORE.md](../../../docs/exchange/r50/jan01a/PARTNER_SCORE.md) · [Report builder](../../../scripts/r48_reports.py)
