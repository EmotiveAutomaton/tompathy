# TP276 · Community Alignment histories

This input pass completes the roster screen in [ROOM_INPUTS.md](ROOM_INPUTS.md) before any new fit. It carries no independent verdict. The [joint room test remains held](../../r48/R47-TP276-hold.md).

## Which question can the data answer?

At the second or later menu, can a person's earlier stated preference improve prediction of their current preference? Each row supplies the prompt, four answers and preferred answer at successive turns. The recorded choice identifies which of the four a person preferred. We lack a separate record of which text appeared on their screen before the next prompt. Use the preferred answer as a preference cue. Leave actual exposure and causal effects of delivering that answer unresolved.

Use the same conversation and assessor throughout. Start with the first menu. Stop the history at the first missing field, unrecognized choice or duplicate answer. Also exclude a menu if an answer repeats its prompt. Compare after case and whitespace normalization, but keep the original strings for exact vector lookup. Never skip over a broken link. For the current menu, index the preference cue only from the immediately preceding menu. The opening has no such cue. A change in the current choice cannot change its predictors. Never encode a chosen label, ID, feedback, later prompt or profile.

## Blind roster checks

| Turn | Complete through this turn | Distinct throughout |
| --- | ---: | ---: |
| One | 89,623 | 89,440 |
| Two | 82,596 | 82,221 |
| Three | 40,241 | 39,906 |
| Four | 19,191 | 18,963 |

The source holds 90,256 rows. Each of the 89,440 retained starts has a distinct conversation key. Checking the conversation, assessor and turn jointly found no conflicting earlier selections or continuation prompts. A check keyed only by assessor, previous prompt and selected reply found eleven histories with several continuations. Do not join on that weaker key.

The 141,090 later menus involve 3,374 assessors. Connect assessors through any shared normalized prompt in the retained histories, including the opener. Use these components throughout the later panel. Group the opening-only comparison separately on all opening assessors. The later panel has **135 components**, the largest containing **68,580 menus**. Preserve it intact. Report the support by fold and a sensitivity excluding that component. An ordinary row split would misstate the independent support.

## Private checkpoints

Intern exact strings once across all eligible turns. In first-occurrence order, form parts of up to 49,152 distinct strings and stably sort by length within each part. Bind every part back to the original positions. Look up the previous signed base and head banks together. Reuse exact task-only base matches where available. Encode only missing strings. Save every batch of 32, including a partial last batch. Keep the index, previous-choice links and all feature arrays on Spark. Verify the frozen sources, ordering, batch hashes and assembly without inference after release. This inventory prepares the comparisons. It supplies no evidence that one model predicts better.
