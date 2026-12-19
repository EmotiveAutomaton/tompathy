# December 19 · what remains when the easy cues are removed?

These exploratory checks use already studied material under the [campaign registration](REGISTRATION.md). They keep every published result and its decision. The initial [six next comparisons](NEXT.md) take precedence. Unit IDs, cases and comparison rules below are fixed before scoring. Every new block still needs an actual release, a fresh code and input manifest, and ordinary local admission. No new source, transfer, reservation, parallel worker or wider clock.

## Spark CPU · independent questions about preference

The [original vote forecast](../../r48/R42-TP228-votes.md) found little benefit from adding context to pooled features. [Word overlap](../../r48/R42-TP228-overlap.md) also missed. Neither comparison tells us which simpler cues carry predictive information once competing cues are present. Hold the existing context model and its saved scores fixed. Refit one reduced rival per question. Remove all interactions involving the omitted column as well as its main effect. For the word family remove shared prompt words too. Each omission gives a different conditional comparison. Never add these gains together.

| Unit | Omitted information | Question |
|---|---|---|
| TP228-completion | Finished mark and missing indicator | Does a reader mark contribute beyond words and style? |
| TP228-size | Character and word counts | Do explicit length terms add information once text is present? |
| TP228-subwords | Character trigrams | Does spelling or punctuation add anything beyond word counts and style? |
| TP228-words | Word counts and word overlap | Do word identities help when character trigrams remain? |
| TP228-layout | Newline count, code fences and bold markup | Do visible formatting cues help independently of verbosity? |
| TP228-tone | Question marks, exclamation marks and the fixed refusal prefix | Is there a residual contribution from these surface markers? |
| TP228-diction | Both lexical representations and overlap | Can the remaining style and prompt interactions recover the full forecast? |
| TP228-presentation | Length, formatting and punctuation together | Does presentation as a group carry information after retaining text, refusal and completion? |

Use the existing 40,000 Arena comparisons on Spark. Keep one vote per whole dialogue. Exclude identical, unusable and tied pairs in these binary comparisons. Use draw one to fit and validate and draw two to test. Separately apply the original 60/20/20 normalized prompt split. The two panels overlap. Check every restored full-model loss against the parent. Use its exact development grid for the reduced challenger. Report both raw losses, rival minus full-model loss and a 95% interval from 2,000 whole prompt-group resamples of the fixed predictions. Keep all and unseen prompts, one and multiple turns, long and short answers separate.

For each split and question, refit 200 controls. Change only the orientation of the omitted block by one random sign per prompt group, including all occurrences of the prompt. Keep the remaining matrix and rival untouched. Include three excluded trials per split. The screen is .005 nats with positive lower endpoint. At 21 false passes the comparison is void. All are exploratory, with no selection of a winner. A large effect can reflect model or formatting habits. A small effect may reflect redundant cues. Neither identifies correctness, endorsement, a voter trait or welfare.

The previous overlap comparison took 2,027 s. Eight comparisons at that rate imply 4.5 hours before allowing for differences in sparsity, convergence and checks. Use a measured admission estimate per comparison, record actual progress and stop at the existing safety thresholds. The number of seconds permitted is not the amount of coverage delivered.
