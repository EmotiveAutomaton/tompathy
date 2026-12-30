# TP285 · six directions within Spark

These are the Spark portion of [the transfer study](REGISTRATION.md). The [workstation comparisons](TRANSFER_W.md) retain their original matched-pair design. No transfer prediction across the three Spark sources was read to choose this procedure. The results can describe how far a representation travels between these particular tasks. They cannot show that a persuasion award, willingness to repair and client change talk measure the same thing.

## What counts as one independent example

Use the archived 384-dimensional base and Glass38 matrices for the same opening and response, taking response minus opening. Reconstruct the signed row indexes before any fit. Use only the frozen feature banks. Retain all rows in their original groups and give each group equal weight.

| Source | Outcome used in cross-entropy | Group kept together |
| --- | --- | --- |
| ConvoKit Winning Arguments | The original direct reply received a persuasion award, coded 1 or 0. | Whole thread |
| Cheng et al. (2026), Study 3 | The repair score on the first complete exchange, expressed as (score − 1) / 6. Hold if any score falls outside the assumed 1 to 7 interval. Exclude trust from the outcome. | Connected components of scenario number and identical normalized opening |
| AnnoMI | On the next client turn, translate change minus sustain votes from [−1, 1] into [0, 1]. Neutral receives half credit. | Transcript |

Keep the fractional outcomes continuous in the loss. They represent relative scores. They do not estimate event frequencies. Check for missing or out-of-range outcomes and mismatched input indexes before fitting. No result uses the later client utterance as a feature.

## Comparisons

Use five disjoint target folds. Within each fold choose 0, 32, 64 or 128 nested target training groups in a fixed seeded order. Use the same folds and order for both sources and all four representations. A budget must be available in **every** fold. In particular, 133 transcripts cannot supply 128 training transcripts when a fifth are held out. Leave that cell empty.

Fit centering, standard deviations, rank-38 axes and the 346-dimensional orthogonal complement of the base-to-Glass38 cross-covariance using the source groups alone. Compare Glass38, rank-38 SVD, full 384 and Glass38 with the orthogonal complement. Fit the signed ridge on all source groups and the admitted target groups with equal total weight per group, an unpenalized intercept, penalty 100 and twice the fitted value as logit. Adapt the coefficients only. Save every fold, adaptation list, group, label and logit locally.

Report mean log loss in nats. For each direction resample the target groups 2,000 times with replacement, keeping all arms and budgets paired. Report each dense rival's loss minus Glass38 loss and minus the combined model's loss. A positive difference favors the indicated model. Retain both rivals, the 0 and 32 budgets and the stricter joint gate from the packet. These six directions and two workstation directions cannot supply a complete 20-direction test. Do not transport dense heads, scores or records.
