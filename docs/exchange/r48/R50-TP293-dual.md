# R50-TP293-dual · Does adding the speaker’s voice predict when the other person will answer?

**1. Question and registration.** Does adding the speaker’s voice predict when the other person will answer? Adding the voice should save at least .008 nats per turn over words alone and over words with a matched stranger.

**2. Sample and exclusions.** Seamless Interaction, first-person segments. Predict partner voice onset within one second after a non-overlapping utterance. Use complete encoder windows and a resampler margin. 4,982 eligible turns with 949 prompt replies in 26 connected components. The full inventory had 12,444 usable intervals in 27 components.

**3. Calibration.** Five component-disjoint folds. The worst held carrier value was .084749 against .15. Positive values favor combining the actual voice and words. Use 2,000 whole-component draws, weighted by turns and equally by component.

**4. Result.** **Missed.** At ten directions, adding voice cost .009836 nats per turn versus words. At thirteen it cost .006962. Both intervals included zero. The joint predictor also lost to voice alone at both sizes.

| Size | Rival | Rival loss | Joint loss | Per-turn gain [95%] | Equal group gain [95%] |
| --- | --- | --- | --- | --- | --- |
| 10 | Words | 0.6322613 | 0.6420971 | -0.0098359 [-0.0215190, +0.0051035] | -0.0032834 [-0.0184226, +0.0106452] |
| 10 | Voice | 0.4994977 | 0.6420971 | -0.1425994 [-0.2515669, -0.0359959] | -0.0559117 [-0.1128639, +0.0016099] |
| 10 | Words + stranger | 0.6358444 | 0.6420971 | -0.0062527 [-0.0214414, +0.0202659] | +0.0092003 [-0.0081383, +0.0279270] |
| 13 | Words | 0.6322613 | 0.6392232 | -0.0069619 [-0.0139253, +0.0045731] | -0.0022893 [-0.0167372, +0.0103506] |
| 13 | Voice | 0.5001671 | 0.6392232 | -0.1390561 [-0.2412966, -0.0367353] | -0.0543417 [-0.1137790, +0.0058970] |
| 13 | Words + stranger | 0.6379152 | 0.6392232 | -0.0013080 [-0.0106133, +0.0240666] | +0.0019957 [-0.0182036, +0.0245256] |

**5. Competing explanations.** The sign against the stranger changes with component weighting. Equal-group sensitivity had 173 of 200 recoveries in calibration versus 200 for the turn target. Voice alone has fewer fitted coefficients.

**6. Engine decision.** Record a miss against both required rivals. Preserve the registered comparison and the alternative weighting.

**7. Scope.** The original windows can delay a forecast by several seconds. This outcome cannot establish interruption, repair, a speaker’s intent or immediate feedback performance.

[TP293-dual.json](../../../docs/exchange/r50/jan01a/results/TP293-dual.json) · [REGISTRATION.md](../../../docs/exchange/r50/jan01a/REGISTRATION.md) · [SPEECH_SELECTION.md](../../../docs/exchange/r50/jan01a/SPEECH_SELECTION.md) · [STAGE0_QUALIFICATION.md](../../../docs/exchange/r50/jan01a/STAGE0_QUALIFICATION.md) · [TP293_ESTIMAND.md](../../../docs/exchange/r50/jan01a/TP293_ESTIMAND.md) · [DUAL_CLOCK.md](../../../docs/exchange/r50/jan01a/DUAL_CLOCK.md) · [PARTNER_SCORE.md](../../../docs/exchange/r50/jan01a/PARTNER_SCORE.md) · [Report builder](../../../scripts/r48_reports.py)
