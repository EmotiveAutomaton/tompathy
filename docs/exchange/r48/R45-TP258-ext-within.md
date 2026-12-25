# R45-TP258-ext-within · Does the award comparison depend on which reply receives the extra prediction?

**1. Question and registration.** Does the award comparison depend on which reply receives the extra prediction? If the information depends on reply identity then shifting should reduce held performance.

**2. Sample and exclusions.** Winning Arguments (Tan et al., 2016), TP258-in-domain and TP258-order. Both forecast file hashes verified on Spark. 6,369 fixed replies in 1,418 threads, 3,901 writers. Each outcome has at least 11 writers. Keep singleton predictions unchanged.

**3. Calibration.** Original gains match exactly. The shift fixture agrees with explicit rotations within 1e-12. Whole-thread bootstrap with 2,000 draws. The parent had zero score-only null calls and 1,000/1,000 middle-dose recoveries.

**4. Result.** **Description.** Shifting the model change within a thread cost .006332 nats in the original comparison. With equal access to length, order and courtesy the cost was close to zero. The two shift contrasts differed by .006351 nats.

| Held difference, nats per reply | Estimate | 95% low | 95% high |
| --- | --- | --- | --- |
| Matching vs shifting | 0.006331971 | 0.001318692 | 0.01096717 |
| Same, equal access to plain cues | -1.9495e-05 | -0.0002725588 | 0.0002361654 |
| Difference between contrasts | 0.006351466 | 0.001531594 | 0.0107911 |
| Hybrid vs scores | -0.01316592 | -0.01809017 | -0.008056697 |
| Hybrid vs scores, equal cues | 3.220859e-05 | -0.0002378343 | 0.0003100901 |

**5. Competing explanations.** Average over every other donor in the thread. Change the entire hybrid-minus-scores logit, including coefficient changes. The earlier control moved only the orthogonal residual across discussions.

**6. Engine decision.** Keep the original negative result and the near-zero controlled result. A fixed change with and without the same plain cues would separate cue access from retuning.

**7. Scope.** The two recipes also use different shrinkage and selection. This contrast alone cannot isolate an effect of posting order.

[TP258-ext-within.json](../../../docs/exchange/r45/dec23a/results/TP258-ext-within.json) · [REGISTRATION.md](../../../docs/exchange/r45/dec23a/REGISTRATION.md) · [GPT_PREFLIGHT_REVIEW.md](../../../docs/exchange/r45/dec23a/GPT_PREFLIGHT_REVIEW.md) · [Report builder](../../../scripts/r48_reports.py)
