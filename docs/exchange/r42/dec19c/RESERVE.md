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

## Workstation · do stable directions travel?

The [masked fits](../../r48/R42-TP225-mask-grid.md) and [matched length control](../../r48/R42-TP225-control-grid.md) both reconstructed more variation as width rose. Even a smooth distribution with no distinct groups could have stable directions. Test that explanation before naming any group. Keep the same 6,600 Crowd-enVENT and 7,666 ISEAR reports, writer and duplicate groups, five outer folds, inner validation sets and training halves. No names, outcomes or outer scores enter these comparisons. All work stays on W.

* **TP225-transport and TP225-transport-control** use the existing masked and matched control dictionaries respectively. Pair each width, method, fold and start across archives, 1,125 pairs per view. On each target development fold compare the local fit with the imported dictionary and its original training mean. A third score keeps the imported directions and replaces only the mean with the target training mean. Divide all three errors by the same target sum of squares about its training mean. Report both changes from the local score and matched direction cosines. Good reconstruction after recentering alone would implicate a shift of origin. Good reconstruction with poor direction matches would support a shared space while leaving individual directions unidentified.
* **TP225-smooth** generates independent normal clouds with the masked training covariance in expectation. Estimate moments anew inside each outer training partition, excluding inner validation. Use the original group sizes and eight draws per fold and width, including PCA. This checks one rival to a discrete grouping. It cannot complete the full matched-null screen.
* **TP225-final, TP225-early and TP225-late** compare the last usable token at layer four and content means at layers two and five against the masked layer-four mean. **TP225-match-final, TP225-raw-final, TP225-early-control and TP225-late-control** supply the corresponding last-token and matched-length contrasts in reserve. Freeze widths 2, 3, 4, 6, 8, 10, 14, 20 and 32, eight starts, one deterministic PCA fit per observed fold and width, and the existing hard, simplex and cone methods. The six-unit first block has 2,250 paired transfers and 9,630 development fits plus excluded pilots. At the earlier control grid’s 1.77 seconds per fit that gives about 4.7 hours before transfers. Allow up to 2,400 seconds per transfer unit and 8,400 per fit unit, with a fresh clock check at admission.

## Workstation device · separate the encoder choice from the fitted method

On the same folds compare sparse and continuous autoencoders with equal settings across views. [G80-wide](BOUNDARY.md) first checks the open width boundary at 48 and 64. The next three use the original nine widths. G80-control supplies the matched mask length. G80-raw restores original wording. G80-final uses the masked last usable token. The latter two close gaps in the comparison since raw simplex and cone scores alone cannot isolate masking from method. The verified G80-late pace near 1.7 seconds per fit suggests about five hours for 10,880 fits. Three warmups per source and job are separate. Keep the existing wide and control caps. Allow 9,000 seconds for each new device view.

Only these exact serial plans qualify. Replace the unused 191 and 196 drafts with 199 after block 190 releases. Each successor requires the predecessor’s exit, hardware release and full artifact check. Disallow reordered, partial or extended plans. The G60 reservation and active snapshots stay in force.

| Block | Device jobs, in order | Contrast |
|---|---|---|
| 199 | G80-wide, G80-control, G80-raw, G80-final | Width, mask specificity and last-token sensitivity |
| 201 | G80-raw-final, G80-control-final, G80-early-final | Mask specificity at last token and early-layer sensitivity |
| 203 | G80-late-final, G80-early-raw, G80-late-raw | Late-token replication and raw layer effects |

Reserve plans never extend the Sunday cutoffs. The one-standard-error rule inside a measured rate band, median half-match of at least .85 and the matched-null 95th percentile still apply. No individual curve, population swap or pooling choice earns a label or restores a failed gate.
