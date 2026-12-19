# Spark CPU · what accounts for the two small changes?

These follow-ups are exploratory. They use earlier exposed panels in place and add no new input, transfer or reader inference. The observations that prompted them remain on record. Each unit requires a fresh plan and its own output. None qualifies a product change or a claim about a writer's true feelings.

## A bounded response scale and unequal histories

[TP233-rebound](../../r48/R42-TP233-rebound.md) used strict tails beyond the training tenth and ninetieth percentiles. The cutoffs were 1 and 5 on a 1–5 reading. Consequently the strict features were identically zero and the reported zero gain cannot test recovery. The generated “sparse coverage” entry refers to empty tails. The original table stays as filed.

* **TP233-endpoints** uses two new indicators for the lower and upper support points. Verify the training limits equal the registered endpoints and that both indicators occur. Compare the two together against the original linear fit on identical next-post pairs. Report next minus current reading separately for each endpoint, with writer uncertainty. Shrinkage after selection is mechanically expected. A forecast gain would address nonlinearity only. Ceiling 900 seconds. The strict version took 19.3 seconds.
* **TP233-balanced** follows [TP233-observation](../../r48/R42-TP233-observation.md). The seven-day log-loss gain of .005236 with equal writer weights had an interval spanning zero. Giving each opening equal weight instead gave a loss. Weight the training rows inversely by their writer's training count, then normalize to sum to one. Apply those weights to location, scale, intercept and both ridge fits. The development selector and test comparison already used equal writer weights. Check that equal cluster sizes reproduce the ordinary fit. Ceiling 7,200 seconds. The earlier model took 30.2 seconds.

Keep the [original temporal splits, controls and .005 threshold](OBSERVATION.md). The log-loss score clips predicted probabilities. The secondary binary squared error is on the raw linear forecast. No finding depends on privately inspecting an individual writer.

## Are shared words doing the work?

[TP228-votes](../../r48/R42-TP228-votes.md) compared a joint prompt model to the better development rival. The gain was small and reversed on the prompt split. Separate the mechanisms before interpreting that difference. Keep the previous decisive ballots, two split definitions, ordering and normalization. In the first two comparisons recover the development-selected style or pooled rival from the original weights file. Verify its held-out loss against the parent. Use the same answer features throughout.

1. **TP228-overlap** adds only the 4,096 prompt-overlap columns to the pooled answer model.
2. **TP228-interaction** adds only 40 interactions of prompt characteristics with answer style.
3. **TP228-finish-free** removes both the finished mark and its missingness indicator, including all eight corresponding interactions. Refit both ordinary rivals without these columns, choose by development loss, then test the two focal blocks jointly.

At each split select the regularization penalty from 1, 10 and 100 and the score multiplier from .5, .75, 1, 1.25, 1.5 and 2 by development log loss. Report whole-split and overlapping subgroup results. The primary is transport to draw two. The pooled prompt split checks sensitivity. Require a gain of .005 nats with positive lower endpoint over 2,000 paired resamples of normalized prompt groups. Refit 200 false orientations of the added difference block per split. Draw one fair sign per prompt group, preserving all ordinary features, labels, group assignments and splits. At 21 false passes void the corresponding comparison. These are falsification controls, not independent datasets.

Each unit has a ceiling of 8,400 seconds. The earlier full refit pilots took about 13 seconds for three candidate models together. Time three excluded trials per split, require room for the remaining runs at the maximum trial time times 1.25 and a two-minute release allowance, then save each fit separately. No failed gate changes. [Vote operator](../../../../scripts/w39_dec19c_ablation.py) · [Posting operator](../../../../scripts/w39_dec19c_observation.py)
