# R45-TP262-compression · Does making a prior question easier to predict signal that the next speaker will engage?

**1. Question and registration.** Does making a prior question easier to predict signal that the next speaker will engage? A larger drop should accompany more engagement.

**2. Sample and exclusions.** DeliData, Karadzhov et al. Frozen SmolLM2 135M on CPU. 500 rooms screened. 962 windows in 358 rooms. Five room-disjoint folds and 2,000 room resamples of held predictions.

**3. Calibration.** Descriptive only. Resample entire rooms. No Holm test.

**4. Result.** **Description.** The extra feature gave no clear gain in predicting the next speaker’s engagement words. Both intervals include zero.

| Measure | Estimate | 95% low | 95% high |
| --- | --- | --- | --- |
| Gain in nats | -0.000793883 | -0.004209426 | 0.002643702 |
| Adjusted slope in standard deviations | -0.05337572 | -0.1171938 | 0.01164003 |

**5. Competing explanations.** The baseline contains explanation length and surprise. The added feature measures the drop in loss on the same earlier question after appending the explanation.

**6. Engine decision.** Retain the comparison without an uptake or learning claim.

**7. Scope.** The next speaker may differ from the questioner. The cue counts words, and the likelihood uses bounded context. A speaker can appear in several rooms.

[TP262-compression.json](../../../docs/exchange/r45/dec23a/results/TP262-compression.json) · [REGISTRATION.md](../../../docs/exchange/r45/dec23a/REGISTRATION.md) · [GPT_PREFLIGHT_REVIEW.md](../../../docs/exchange/r45/dec23a/GPT_PREFLIGHT_REVIEW.md) · [Report builder](../../../scripts/r48_reports.py)
