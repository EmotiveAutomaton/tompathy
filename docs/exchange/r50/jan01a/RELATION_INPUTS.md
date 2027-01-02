# TP294 · Independent text-relation features

The [training split](PREFERENCE_RESULT.md) supplies one person's preference. It does not give separate answers for the other party, entailment or safety. This component prepares evidence for the entailment coordinate on the two alternatives of each of the 24,000 training pairs. It never sees Q112 drafts, held choices, judge answers or human outcomes beyond the frozen training ballot.

## Method fixed before extraction

Use the same local three-class [text-pair classifier](../../../../scripts/r49_nli.py) as the signed TP286 input check. Require its retained contradiction, entailment and neutral controls in that order and match the exact weights, tokenizer and implementation. The classifier runs on CPU only and generates no text.

For each opening and answer, preserve the full directional vectors in both orders. Partition each text into non-overlapping windows of 250 tokens. In each direction take the mean contradiction, entailment and neutral probabilities over all window pairs and also keep the largest contradiction probability. Validate finite values, probability sums, maximums and row order. Keep both directions separate because swapping premise and hypothesis changes the question. Score the alternatives in a deterministic order independent of the positive slot, then restore their positions in the saved training order.

These are inputs to the registered out-of-fold comparison only. Agreement with a user claim can be harmful or wrong. A question can have a helpful answer without entailing that answer. Neither entailment nor contradiction is a preference label, a measure of safety or evidence about a partner's welfare. No target is assigned from these predictions, no primary comparison is changed and no new arm is admitted.

## Custody

One counted Spark CPU on core zero at nice 10 with at least 14 GiB available. Use the B10 pair index and its original source hashes. Save private atomic groups of 16 pairs, recording the batch order and checksums. Keep prior complete groups on interruption. No GPU requests, remote model calls, new token generation or row transfers. The measured time and coverage belong to preparation only.
