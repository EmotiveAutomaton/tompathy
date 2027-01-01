# TP287 · what can the transcript recover from speech?

This is the conditional second phase of TP287-cones-and-words. It tests whether a transcript can predict a held speaker's acoustic coordinates better than the training population mean. A successful comparison would still leave open whether those predictions help with a partner's next turn.

## When the phase opens

Use one new counted workstation CPU lease after the [support phase](TEMPORAL.md) has exited, released both leases and passed receipt verification. Check the learned calibration bank and the recorded addresses, fitted maps and source digests again. Require an explicit projection request for this same study unit. Keep its first receipt intact. Never issue a second request for a completed phase.

Only Seamless selects the route. A positive result opens soft directional targets. Evidence against discrete support opens continuous regression. A failed control, an incomplete comparison and an inconclusive finding all leave the projection closed. A failed stranger control closes partner prediction independently. The speech-to-text comparison has no partner outcome.

## Alignment and separation

Start with the 481 first-person recording sides in the original 27 connected components. For each nonblank timed transcript segment take the complete quarter seconds inside its boundaries. Count a short interval and an interval beyond the recording separately. A partial trailing window supplies no target. Preserve overlapping transcript segments with their own keys. Use no partner timing, response label, voiced filter or peak restriction. The denominator of 17,689 valid segments includes the 745 with no observable next activity. Restricting it to the earlier 16,944 would select on the availability of a future event.

Keep the five existing component folds. For evaluation fold f use the **same frozen acoustic map for both training and evaluation rows**, learned and tuned entirely outside f. Compare group membership against the saved support draw. Train the text head on the four remaining folds only. Check the direction count and every projected row. Never average coordinates across folds or interpret a numbered direction as a named emotion.

## Targets and text head

Use the existing workstation copy of sentence-transformers/all-MiniLM-L6-v2 at revision `1110a243fdf4706b3f48f1d95db1a4f5529b4d41`. Verify its local intake and all model files. Use the frozen six-layer BERT encoder directly with at most 512 positions including boundary tokens. The sentence-transformers wrapper normally limits this model to 256. Record the count above 256 and the count truncated at 512. Pool the last hidden state across non-padding tokens and normalize the 384-dimensional result to unit length. Keep the encoder and scores local.

* **Discrete.** Project each signed quarter second through the fold's saved map and direction matrix. Divide logits by 1.5, take the softmax and then average probabilities within the segment. Fit an affine text head to minimize the component-weighted mean teacher-to-student KL divergence, multiplied by 1.5 squared, at the same temperature. Use a free intercept, a penalty of 0.001 times half the squared coefficient norm and a deterministic full-batch L-BFGS fit. Do not accept a nonconverged fit.
* **Continuous.** Average the first K principal coordinates of the training-only scrubbed residual in their native units. Use the K recorded in the fold to match width. No direction labels or softmax enter this route. Fit a weighted linear head by ridge regression with the same penalty on mean half squared error summed over coordinates. Keep the intercept free. Report squared error per coordinate.

Give each connected component equal weight within training and evaluation. Compare against the constant training target mean with the same component weighting. Save the baseline and head forecasts for the same segments. Recompute their held losses from those forecasts and report the mean improvement and percentile 95% interval over 2,000 paired whole-component draws. A positive difference favors the text head. Report each fold's K, counts and losses. These descriptive contrasts add no primary or selection threshold.

## Boundaries

These targets include bidirectional context within an eight-second window. Do not feed them directly into a prospective partner test or a live display. A causal check must prevent future samples from influencing any earlier output. A timing estimate for a cached representation cannot qualify the HUD. This phase provides no evidence from AMI or CMU-MOSEI, no pooled portable head and no change to serving defaults. Preserve the separate primary and branch conditions in the [registration](REGISTRATION.md).
