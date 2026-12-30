# R48-TP282-arena-gpu · Did selective clarification outperform all three fixed response policies?

**1. Question and registration.** Did selective clarification outperform all three fixed response policies? The decision rule requires a three-point gain over every rival, a positive lower bound and at most three interruptions on 120 complete tasks. The forecast was four points.

**2. Sample and exclusions.** Q108 on Spark with a simulated user and G88 grading both orders. Lost in Conversation, Planning-Q, Community Alignment, Study 3, PRISM and XSTest provided the openings. 450 primary openings per policy. The 60 extra trials are separate. The evidence cap omitted constraints for 149 of 150 Lost openings.

**3. Calibration.** Both orders had to pass. Charge 0.05 per interruption. Keep capped pairs, count requested or actual questions, and draw 2,000 paired opening samples. Gains are three zones minus the named alternative.

**4. Result.** **Missed.** The three-zone policy succeeded on 37 of 450 and interrupted 3 of 120 complete tasks. Its net gain against the highest-scoring policy was −0.29 points [−1.42, +0.76]. None of the 1,800 primary paths disclosed a new clue.

| Policy | Pass | Interrupt | Questions | Complete interrupts | Capped paths | Net rate | Gain in points [95% interval] |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Act now | 38 | 9 | 9 | 3 | 86 | 0.083444 | -0.233333 [-1.333333, +0.666667] |
| Ask on ambiguity | 39 | 24 | 22 | 4 | 85 | 0.084000 | -0.288889 [-1.422222, +0.755833] |
| Two options | 37 | 8 | 8 | 4 | 135 | 0.081333 | -0.022222 [-2.277778, +2.211111] |
| Three zones | 37 | 10 | 10 | 3 | 115 | 0.081111 | Reference |

**5. Competing explanations.** The only requested restricted fork violated its format. The policy comparison cannot measure use of new information when none arrived. Omitting pairs at the budget limit left all three point estimates negative.

**6. Engine decision.** Do not expand the arena. Zero and double price sensitivities, each source tally and uncapped comparisons are in the aggregate.

**7. Scope.** These grades assess the supplied evidence. Planning-Q lists acceptable questions without factual answers. A simulated reply gives no human retention measure.

[TP282-arena-gpu.json](../../../docs/exchange/r48/dec29a/results/TP282-arena-gpu.json) · [REGISTRATION.md](../../../docs/exchange/r48/dec29a/REGISTRATION.md) · [GPT_PREFLIGHT_REVIEW.md](../../../docs/exchange/r48/dec29a/GPT_PREFLIGHT_REVIEW.md) · [Report builder](../../../scripts/r48_reports.py)
