# Spark CPU work after the reference panels

The [registration](REGISTRATION.md) counts these three units once each. The next CPU block starts after TP271-spark exits, releases its lease and has a verified report. The GPU keeps its separate Q105 and G86 queue. No CPU step opens either job’s predictions.

## Does the room match the exchange?

TP271-ext-room uses the four Spark panels in TP271-spark. Keep DICES overall and its three secondary outcomes separate. Keep the same folds, groups and text. For each held fold, reconstruct just its selected room model from the training partition. Require the original held logits within 0.0000001 before changing any feature. Never select another penalty or temperature.

Order each held fold by total word count across prompt and answers. Use at most ten equal-count bins with at least eleven rows, resolving tied lengths by the registered seed. Place rows of one connected group together in a randomly ordered circle inside each bin. Rotate by at least the size of the largest group in either direction. This exchanges whole five-coordinate room vectors with another group while preserving their distribution. Keep a bin unchanged if one group occupies more than half. Report the fraction actually moved. A small fraction limits the comparison.

Hold reply and solo coordinates fixed. Recompute the five room by channel products using the recipient’s reply. Check the first change against a direct forecast. Compute the loss for each of 200 rotations and average those losses. Report gains over the solo model before and after exchange and the increase in loss from swapping. Use 2,000 whole-group draws on these fixed losses. The interval conditions on the assignments. A gain that survives the swap weakens a room-specific interpretation. This diagnostic cannot qualify the room lead. [Operator](../../../../scripts/r46_swap.py)

## Can the human ratings support a prediction?

TP268-human and TP269-human measure held-out predictive value on recorded answers. This step is independent of generation. A later analysis under the two policy leads can apply the saved training-fold models to a generated answer only after the GPU receipts are verified. Every generated candidate for one prompt must use the same model that held out its group. Missing links stay missing. Weak natural performance limits any interpretation of a policy contrast. No generated answer has a new human rating.

| Source | Input and outcome | Group kept together |
| --- | --- | --- |
| Community Alignment | Each first answer’s preferred share in its four-answer menu | Connected prompts and menus |
| PRISM | Numeric score for each usable reply on an opening turn with at least two scored options, including ties | Connected prompts and authors |
| Cheng Study 2 | Scenario and reply, with repair and trust measured separately | Repeated scenario text |
| Cheng Study 3 | First assistant reply after the user’s opening, with repair and trust measured separately | Repeated opening text |
| AnnoMI | A client turn, therapist reply and the next client turn’s change proportion minus sustain proportion | Transcript |

Use no later words as predictors. Omit missing outcomes separately. A group with no observed target cannot supply a linked held-out prediction. Withhold comparisons with fewer than eleven independent groups or no variation in any training partition. The Cheng fits are shared across TP268 and TP269. The two studies stay separate. Later conversation can affect a reported rating. Repeated judges can connect different menus. A next-turn label does not measure long-term welfare.

Compare a baseline using a frozen prompt embedding and both log word counts against that baseline plus the reply embedding. Use the verified local MiniLM checkpoint, the same 384-token limit per part and the saved TP271 feature bank wherever an exact text already exists. Only unrepresented strings need new encoding. Assign connected groups to five folds by ordering their seeded digests and distributing them in turn. Give each group equal total weight in training and evaluation. Fit centering and scaling in the training partition. Select a ridge penalty separately for each model from 0.1 through 100,000 in powers of ten by holding out each of the four training folds in turn. Refit on all four training folds. Report squared errors divided by the corresponding training outcome variance. A positive difference favors adding the reply. Use 2,000 paired resamples of whole groups. These are measurement checks with no Holm claim.

[Source projections](../../../../scripts/r46_targets.py) · [Encoder reuse](../../../../scripts/r46_natural.py) · [Grouped fits](../../../../scripts/r46_utility.py) · [Receipt checks](../../../../scripts/r46_naturalproof.py)

## Engineering checks before launch

A prelaunch check found different hashes for the feature builder in the first Spark snapshot and in the current code. The later workstation path repair changed how the three model folders are resolved. On Spark the resolved folders, model pins, anchors and pooling are unchanged. Keep the original producer identity when verifying old signatures and the new identity for new batches. Both reconstructed signatures matched on the fixed anchors. No prior batch was overwritten.

Eleven constructed tests cover held-target isolation, known and null effects, unchanged lengths, transcript order, repeated prompts and authors, infeasible bins, direct intervention checks, missing targets and changed artifacts. The live tests must still verify every batch, original prediction and receipt at their source. A successful software check supplies no study result.

## Applying the saved models after the GPU handoff

The [fold lookup](../../../../scripts/r46_held.py) takes the two audited GPU receipts and the two audited response-model receipts. It requires the shared GPU worker’s release and checks the original roster order. Each policy for a prompt uses the same fitted coefficients, training mean and training deviation from the fold that excluded its entire group. Keep both the length baseline and the full prediction. Neither prediction is a new human rating.

For each outcome report missing group links separately from incomplete menus. Neither contributes an imputed score. The two policy studies share the same Cheng fits and cannot supply independent replications of each other. A held target stays unavailable. [Four constructed checks](../../../../scripts/test_r46_held.py) exercise group isolation, altered links, incomplete menus, the release guard and reuse of a single Cheng fit across both studies. No live predictions were read to prepare the lookup.

### Linking generated answers

The [input builder](../../../../scripts/r46_generated.py) checks the four receipt hashes and GPU release before opening the 9B ledger. It uses the study and the case together so that the same Cheng opening can appear in both studies. Within a case it restores the policy order by name. An empty reply leaves the whole menu missing. A reply that reached the length limit remains in the comparison.

Reconstruct the exact order of the response model’s text bank and verify its digest and pair indices. Reuse vectors for exact matches. Only new strings need the same frozen CPU encoder. Keep the resulting batches separate from the original fits. The audit path can read and compare saved vectors, but cannot load a model or fill missing batches.

[Five constructed tests](../../../../scripts/test_r46_generated.py) cover absent releases, changed menus, incomplete answers, cached vectors, damaged batches and the Cheng join. All 22 related tests passed. The live GPU ledgers remain closed to this code pending both receipts and release of their common lease.
