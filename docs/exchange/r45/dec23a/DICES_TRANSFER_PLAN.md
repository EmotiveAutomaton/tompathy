# Round 45 supplemental check · TP258-ext-dices

December 25, 2026, before extracting DICES scores. This is an exploratory follow-up to [TP258-distill](../../r48/R45-TP258-distill.md) and [TP266-dices](../../r48/R45-TP266-dices.md). The [December 24 close](CLOSE.md) and all five lead decisions stay frozen. The original DICES disagreement estimate was known. The new question arose from the owner's prerequisite review.

## What can be recovered on Spark

The saved appraisal artifact has coefficients and centering terms as well as prior predictions. Can all 38 scores be produced on another dataset with the original frozen encoders? If so, does adding the scores improve prediction of rater disagreement compared with simple response features? This checks the DICES part of TP266. It cannot settle the MultiPref comparison, validate a voice head or substitute for cross-forum transfer.

Use the released DICES-350 projection in place. Verify the staging marker, pretrained encoders, prior component receipts and appraisal file. Read only item and rater keys, response, context for grouping and the whole-conversation category. Require 350 items, 123 raters, the original distinct-pair estimate and one complete panel. Keep repeated normalized responses or repeated nonempty contexts in the same connected component. Use five deterministic component folds. Split raters into two disjoint panels by ordered seeded hashes. Predict each panel using the other panel on training items. No demographics, text exports, downloads or retraining of the frozen encoders.

## Checks and comparison

Use the 128-token response, never the rater comments. First compare reconstructed scores with cached channel and appraisal outputs on the original corpus. Check individual versus batch scoring on a new input to within .0001. Require finite, nonconstant, distinct outputs for all 38 columns. A failed binding withholds the comparison.

Model the probability that two distinct raters disagree. Use log response length in characters and words, question and exclamation indicators, then add the 38 scores. Fit a ridge logistic model to training panel disagreement fractions with an unpenalized intercept, training-only standardization and a fixed slope penalty of .01 on mean loss. Compare with the unaugmented model on the same items. Report the mean reduction in log loss per pair, in nats, averaged equally over items and panel directions. An improvement of .005 or greater with a positive lower 95% limit merits follow-up only. No tuning on DICES or change to a lead.

Check the disagreement formula on known labels and the fit against no-signal and planted contrasts. Draw 2,000 paired bootstrap samples of connected components and raters within panel with forecasts held fixed. Exclude re-pairing a rater with herself. Require at least 11 raters per released cell. The interval omits refitting and external-domain uncertainty. All intermediate artifacts stay private.

One counted Spark CPU block at low priority with no GPU, about 2–6 minutes based on 350 responses versus 6,369 earlier replies. No allowance increase. File a separate receipt and updated progress, preserving the original 91-unit table and its sealed hashes.
