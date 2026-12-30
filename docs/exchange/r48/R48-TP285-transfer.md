# R48-TP285-transfer · Does Glass38 beat both dense models on eligible Spark transfers?

**1. Question and registration.** Does Glass38 beat both dense models on eligible Spark transfers? Glass38 should have lower loss than rank 38 and full 384 at zero and 32 adaptation groups.

**2. Sample and exclusions.** Winning Arguments uses 6,369 replies in 1,418 threads. AnnoMI uses 4,651 triples in 133 transcripts. Two Spark directions. All 800 Cheng exchanges connect into one group, below the minimum of 11. Hold all four directions involving those exchanges. AnnoMI cannot supply 128 training groups per fold.

**3. Calibration.** Keep five target folds intact. Fit transforms only on the source. Use 2,000 paired draws by target group. The final columns show rival loss minus Glass38 in nats with 95% intervals.

**4. Result.** **Partial.** Rank 38 beat Glass38 in both directions at zero and 32 groups. Glass38 beat full 384 only on the zero-shot transfer to AnnoMI among these four comparisons.

| Direction | Groups | Shots | Glass38 | Rank | Full | Combined | Rank minus Glass | Full minus Glass |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| annomi-to-award | 1418 | 0 | 0.785737 | 0.774927 | 0.774038 | 0.785549 | -0.010811 [-0.013300, -0.008040] | -0.011700 [-0.016589, -0.006516] |
| annomi-to-award | 1418 | 32 | 0.622291 | 0.596943 | 0.562410 | 0.572020 | -0.025347 [-0.028851, -0.021671] | -0.059881 [-0.067909, -0.051619] |
| annomi-to-award | 1418 | 64 | 0.557171 | 0.531236 | 0.517585 | 0.530735 | -0.025936 [-0.029950, -0.021706] | -0.039586 [-0.047537, -0.031972] |
| annomi-to-award | 1418 | 128 | 0.496001 | 0.471797 | 0.483047 | 0.496959 | -0.024204 [-0.028632, -0.019907] | -0.012953 [-0.019878, -0.005703] |
| award-to-annomi | 133 | 0 | 1.022078 | 1.000873 | 1.046453 | 1.066788 | -0.021205 [-0.031790, -0.011313] | +0.024375 [+0.009324, +0.038655] |
| award-to-annomi | 133 | 32 | 0.998261 | 0.975596 | 0.967425 | 0.978607 | -0.022665 [-0.030607, -0.015116] | -0.030836 [-0.044978, -0.017465] |
| award-to-annomi | 133 | 64 | 0.980627 | 0.955348 | 0.927730 | 0.938225 | -0.025279 [-0.032953, -0.018021] | -0.052897 [-0.069093, -0.038121] |

**5. Competing explanations.** The target outcomes differ. A persuasion award and a change-talk vote need not share a representation.

**6. Engine decision.** Retain the partial comparison, including all combined-model contrasts in the aggregate. The two workstation directions stay in their local supplement.

**7. Scope.** Only four of twenty intended directions are available across hosts. No dense prediction crossed hosts.

[TP285-transfer.json](../../../docs/exchange/r48/dec29a/results/TP285-transfer.json) · [REGISTRATION.md](../../../docs/exchange/r48/dec29a/REGISTRATION.md) · [GPT_PREFLIGHT_REVIEW.md](../../../docs/exchange/r48/dec29a/GPT_PREFLIGHT_REVIEW.md) · [Report builder](../../../scripts/r48_reports.py)
