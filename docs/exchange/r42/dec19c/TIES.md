# Can we predict when the ballot is a tie?

The [first forecast](../../r48/R42-TP228-votes.md) fitted a separate tie score using absolute style differences and identical answers. The [prompt interactions](../../r48/R42-TP228-interaction.md) failed to improve the binary winner forecast by the specified margin. A prompt could still help predict whether a judge chooses either side at all. Check this separately before interpreting a small winner gain as an absence of useful information. These six comparisons are exploratory on the two previously seen Arena draws. Keep both original results intact.

Use the 40,000 original conversations on Spark in the [same registered splits](REGISTRATION.md). Use a single ballot for every conversation with a usable turn, including identical answers. The recorded tie is one combined label. It cannot distinguish equal quality from rejection of both options. Verify the parent three-way loss separately on each split using its original conditional scores and saved tie head. The new endpoint is binary tie log loss. It uses no chosen-side label or score as an input.

All rivals include an intercept, the identical-answer indicator and absolute differences of the original ten style columns. Use absolute differences of the original word counts, character trigrams, prompt-word overlap and prompt by style products. Swapping the answers cannot change a feature. Compare the following additions to their own independently tuned rivals.

| Unit | Extra rival features beyond style | Add only |
|---|---|---|
| TP228-tie-text | None | Words and trigrams |
| TP228-tie-context | Words and trigrams | Products and overlap |
| TP228-tie-words | None | Words |
| TP228-tie-grams | None | Trigrams |
| TP228-tie-overlap | Words, trigrams and products | Overlap |
| TP228-tie-products | Words, trigrams and overlap | Products |

Use the same three ridge penalties and six score scales as the winner comparisons. Select by development loss only. Report whole-panel, unseen-prompt, one-turn, multi-turn, long, short, identical and distinct subsets with at least 11 prompt groups. Report gain as rival minus expanded mean loss, with 2,000 paired whole-prompt resamples of fixed test losses. These overlapping comparisons do not count as independent replications.

In each of 200 control refits, permute only the added block across entire prompt groups with the same pattern of split, draw, identity flag and single versus multiple turns. Preserve occurrence order within those strata, including prompts spanning both draws. Leave unmatched groups in place and count exchangeable rows. Stop when fewer than half the eligible rows have an alternative donor in any partition. Keep the rival and labels fixed. Retune the expanded model. Screen at .005 nats with a positive lower endpoint on the whole split. Void at 21 false passes. No new eligibility or individual inference follows.

Start after the [decisive-vote studies](RESERVE.md). Use three excluded trials before each split. At about five seconds per refit the six units together would take about 3.4 hours, with substantial uncertainty from class balance, sparsity and convergence. Each has a 7,200-second ceiling and a timing check. Start only whole feasible units in order, retaining later ones as reserve. All private scores and all refits stay on Spark. Return only verified aggregates and digests.
