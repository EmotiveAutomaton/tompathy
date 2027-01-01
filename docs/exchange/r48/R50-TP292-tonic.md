# R50-TP292-tonic · Does a fitted resting origin improve held conversation reconstruction?

**1. Question and registration.** Does a fitted resting origin improve held conversation reconstruction? A shifted origin should reduce error relative to both zero origin and a separate direction.

**2. Sample and exclusions.** Seamless Interaction. Frozen training and held quarter-second representations from the five conversation splits. 2,070,861 quarters across 32 connected groups, including 174,276 below training motion cutoffs.

**3. Calibration.** Compare squared error per split coordinate across three fits. Positive differences favor a resting origin. Use 2,000 whole-group draws. A constructed constant offset vanished under centering to within 1e-12.

**4. Result.** **Description.** No clear gain over zero emerged. An extra direction had lower error than the shifted origin on both sets. The named tonic effect is unidentifiable.

| Motion | Quarters | Zero | Shifted | Extra | Zero minus shifted [95%] | Extra minus shifted [95%] |
| --- | --- | --- | --- | --- | --- | --- |
| All | 2070861 | 0.245672 | 0.246344 | 0.241407 | -0.000672 [-0.000830, +0.000063] | -0.004937 [-0.005865, -0.004762] |
| Low motion | 174276 | 0.055997 | 0.055431 | 0.052741 | +0.000567 [-0.000330, +0.000783] | -0.002690 [-0.002981, -0.002362] |

**5. Competing explanations.** The extra direction adds capacity. A generic low-motion interval cannot establish disengagement.

**6. Engine decision.** Withhold the SEEKING effect and t statistic. No boredom detector is admitted.

**7. Scope.** There is no independently oriented direction or paired attentive and bored rest label. Centering removes absolute baselines. The anonymous fits can only compare reconstruction.

[TP292-tonic.json](../../../docs/exchange/r50/jan01a/results/TP292-tonic.json) · [REGISTRATION.md](../../../docs/exchange/r50/jan01a/REGISTRATION.md) · [SPEECH_SELECTION.md](../../../docs/exchange/r50/jan01a/SPEECH_SELECTION.md) · [STAGE0_QUALIFICATION.md](../../../docs/exchange/r50/jan01a/STAGE0_QUALIFICATION.md) · [SPEECH_DIAGNOSTICS.md](../../../docs/exchange/r50/jan01a/SPEECH_DIAGNOSTICS.md) · [Report builder](../../../scripts/r48_reports.py)
