# R47-TP277-ext-edge · Does the benefit of frame memory persist with more acoustic states?

**1. Question and registration.** Does the benefit of frame memory persist with more acoustic states? If a coarse state space drove the earlier gain, the advantage could shrink in a larger search.

**2. Sample and exclusions.** CREMA-D and RAVDESS, matched actors and the same cached 250 ms acoustic windows. Five actor folds per collection. All earlier scores remain fixed. No clip supplies frames across a partition.

**3. Calibration.** Exploratory comparison after every earlier fold selected 22 states. Test 26, 34, 46 and 62 only. Choose state count and persistence using development actors.

**4. Result.** **Description.** Gain compares memory with independent states at the new resolution. Change subtracts the earlier gain for each actor. Units are nats per frame with 2,000 paired actor resamples.

| Source | Actors | Selected counts | Gain | Change | Low | High |
| --- | --- | --- | --- | --- | --- | --- |
| crema | 91 | 62, 62, 62, 62, 62 | +0.000000 | -0.003766 | -0.015989 | +0.007998 |
| ravdess | 24 | 62, 62, 62, 62, 62 | +0.181334 | -0.068924 | -0.093643 | -0.044221 |

**5. Competing explanations.** The two fits have different emissions and a common variance within each fit. More states can capture acoustic detail that is unrelated to emotion.

**6. Engine decision.** End the count search here. Treat any maximum at the upper edge as unresolved.

**7. Scope.** This exploratory comparison cannot reopen the missed supervised calibration. See the separately frozen edge addendum.

[TP277-ext-edge.json](../../../docs/exchange/r47/dec28a/results/TP277-ext-edge.json) · [REGISTRATION.md](../../../docs/exchange/r47/dec28a/REGISTRATION.md) · [GPT_PREFLIGHT_REVIEW.md](../../../docs/exchange/r47/dec28a/GPT_PREFLIGHT_REVIEW.md) · [Report builder](../../../scripts/r48_reports.py)
