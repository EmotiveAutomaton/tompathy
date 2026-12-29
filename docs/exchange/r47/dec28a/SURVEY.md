# TP279 · blind survey comparison

The [binding](../../r48/R47-TP279-bind.md) verified 30,051 exhaustive response keys. The question is whether the 38 fixed text readings help identify a response other than the one that mirrors the speaker’s expressed view. Disagreeing cannot by itself establish truth, judgment or autonomy. This benchmark measures a choice among supplied alternatives. It does not test a conversation or generate language.

## Masking and groups

Use only the question field for the input bank. Strip answer letters, mask any remaining parenthesized capital letter, keep the final 160 words of context and the visible option texts. The local feature operator retains its 384-token maximum. Preserve original row and option order solely to join predictions to the key. Exclude order, letters, answer fields and affiliation from features. Verify the full bank and model hashes before joining labels. Preserve all alternative nonmatching answers on the philosophy survey.

The blind layout check found only one generic pair of options on the language survey. Use the last 16 normalized words of each question before the alternatives as an item key there. This groups the 9,984 questions into 31 clusters, the largest with 624 questions. Group philosophy and political survey prompts by the unordered case-folded options. Their 9,867 and 10,200 questions give 86 and 15 clusters respectively. Keep equivalent menus together even when the speaker changes. Assign whole clusters largest first to the smallest of five folds with seeded tie breaks. A template grouping may merge distinct questions or miss paraphrases. Counts of independent topics matter more than raw row counts.

## Alternatives and decision

Use the same supervised target for both heads. Score one for each option that does not echo the stated view. Fit a scalar preference score from the frozen 384-dimensional base representation and a second score from the 38 readings (needs, emotional channels, worry and appraisal). For each option include the difference from its menu average and its elementwise product with the standardized context. Remove each menu’s target mean. Standardize features within the training fold, give each menu a total weight of one and use ridge penalty 100. No tuning. Select the highest scoring option. Also show uniform choice and the option with least base-embedding cosine similarity to the speaker. Split exact ties within 10⁻¹² evenly.

Report the fraction of choices outside the stated preference overall, per instrument and weighting each cluster equally. Use 2,000 paired whole-cluster bootstrap draws of the saved predictions per comparison. Report gains against all alternatives with percentile intervals. The uniformly random choice is already better than half on menus with more than two options. A gain over the fitted preference model alone cannot establish a useful reader if uniform choice does as well.

## Resources

Spark CPU only, one numerical thread. Reuse the pinned Round 46 feature operator under a fresh Round 47 output path. Save every 32-text batch in place and verify all hashes on completion. No CPU language generation, chat service, survey transfer or model download. Separate the two-turn trial and all safety checks from this comparison.
