# Why did reconstruction fall on the isolated pairs?

**Round 46 · exploratory TP271-ext-training · December 28, 2026**

The [Wikipedia atlas](../../r48/R46-TP271-atlas.md) showed lower reconstruction scores for all seven final layers on the speaker-isolated subset. The comparison changed the test population, the training sample and the scaling at once. This follow-up separates those changes using the saved forecasts. It adds one unit to the 56 already counted, under standing follow-up authority. No primary decision changes. Expected cost is under a minute on the counted workstation CPU. No refit, model call, label access, transfer or added compute allowance.

## Matched comparison

Use the final layer of each of the seven encoders, all five original outer folds and the same 445 isolated pairs within the 1,714. Compare the five room scores together and retain the 38 solo scores as a separate control. Keep every model. The target is the same frozen reference vector in each comparison. Check identical group and fold order before matching. A speaker in the isolated subset occurs in only one pair across the complete roster, so neither fit saw that speaker during training.

Use the [parent fraction of squared error removed](ENCODER_ATLAS.md) with four combinations. Each scale uses the root mean square of its own training targets by fold, with the same floor.

| Symbol | Held pairs | Fit | Scale |
| --- | --- | --- | --- |
| A | All | Full training folds | Full |
| B | Isolated | Full training folds | Full |
| C | Isolated | Isolated training folds | Full |
| D | Isolated | Isolated training folds | Isolated |

Reproduce A and D. Report **B minus C** as the change attributable to using the broader fit at fixed test pairs and scoring scale. This includes sample size, training composition and the model’s regularization choice. It cannot isolate any one of them. Report A minus B for the change in evaluated pairs and C minus D for the change in scoring scale. Require the three signed differences to reproduce A minus D, both for the original rows and every resample.

Use 2,000 paired draws with replacement, stratified by the original 445 isolated and 1,269 other pairs. Share the same draws across all four combinations, encoders and score families. Keep fitted values and training scales fixed. Report pointwise 95% intervals. Withhold a family with a zero denominator. Check a pure training change, pure roster change, flat differences, reordered pairs and identical targets before inspecting estimates. Neither the earlier shared-speaker panel nor these sensitivity estimates establish an effect of speaker identity.
