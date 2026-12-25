# R45-TP258-ext-negative · Does pairing the residual with the right reply matter?

**1. Question and registration.** Does pairing the residual with the right reply matter? An informative residual should lose predictive value under reassignment.

**2. Sample and exclusions.** Winning Arguments (Tan et al., 2016). Five thread folds from TP258-in-domain. The prediction rule and chosen penalties are frozen. 6,369 replies from 3,901 writers in 1,418 threads, with at least 11 writers per outcome. Each rotation moved 5,653 replies, keeping unmatched thread lengths fixed.

**3. Calibration.** All original logits reproduced exactly. The expanded score-only null had zero false calls in 1,000 worlds and the middle signal recovered 1,000/1,000. Compare 200 rotations with 2,000 paired whole-thread draws conditional on those rotations. Exploratory interval.

**4. Result.** **Description.** Correctly matched residuals beat reassigned residuals by .005752 nats per reply. The original hybrid still lost .013166 nats against the 38 scores alone.

| Comparison in nats | Mean | 95% low | 95% high |
| --- | --- | --- | --- |
| Original minus scores | -0.01316592 | -0.01825687 | -0.008238893 |
| Reassigned minus scores | -0.01891749 | -0.02128418 | -0.01668004 |
| Original minus reassigned | 0.005751572 | 0.000454027 | 0.01064027 |

**5. Competing explanations.** Rotate the residual contribution among equal-size held threads inside each fold. Keep reply order and all score terms fixed. This can disrupt between-thread context as well as reply matching.

**6. Engine decision.** Test next whether a within-thread comparison retains the signal. The residual mining threshold is still unmet.

**7. Scope.** Better than a randomized predictor does not imply improvement over the simpler model or a transferable trait.

[TP258-ext-negative.json](../../../docs/exchange/r45/dec23a/results/TP258-ext-negative.json) · [REGISTRATION.md](../../../docs/exchange/r45/dec23a/REGISTRATION.md) · [GPT_PREFLIGHT_REVIEW.md](../../../docs/exchange/r45/dec23a/GPT_PREFLIGHT_REVIEW.md) · [Report builder](../../../scripts/r48_reports.py)
