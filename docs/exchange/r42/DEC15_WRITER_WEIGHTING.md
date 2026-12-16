# Exploratory follow-up · December 15

**TP181-TP62 → TP181-TP62-writer-weight.** The [adjusted audit](../r48/R42-TP181-TP62.md) counted each test situation once. Trained features identified the writer on 2.46% of situations, below a rotated median of 3.17%. Writers supplied different numbers of situations. Does that ordering survive if each eligible writer has one vote?

Keep the original 24,850 EmpatheticDialogues situations, disjoint profile and test words, candidate masks, plain features, score scaling and cosine rule. Repeat the summary on the subset with the assigned stem removed. Use the retained frozen vectors and directions. Recover each test writer’s hit fraction and average those fractions with equal weight. Verify every orientation's original text-weighted numerator, denominator and candidate count against the saved ledger before accepting its new summary.

Report the plain and trained accuracies, the median and central 95% range over the same 200 rotations and the signed trained-minus-median gap on each population. A nonnegative gap would make the below-median description sensitive to weighting. A negative gap in both populations would close this branch. No new test of the word classifier, independent directions or writer sampling uncertainty. This is a sensitivity check on one population, outside the registered count of greens.

Use one existing workstation TP181 slot after the current audits. Allow ten minutes for the 202 paired summaries with one durable checkpoint per orientation. No increase in allowance or new reader calls.
