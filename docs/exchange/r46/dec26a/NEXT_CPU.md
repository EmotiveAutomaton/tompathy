# Round 46 · next CPU block

## Workstation

On December 27 at 20:11:57 Pacific, the workstation started block `dec26a-w07` with Wikipedia. The counted scheduler admitted one CPU worker. Its native identity, local and shared leases, all 151 frozen files and all seven queue entries matched the [registered work](REGISTRATION.md). The plan digest is `7263102ba56db775acb81c85d4cca4e593176d0cce2fbe05c2822fef692fa2d3`. There is no time or compute cutoff.

At noon, a check of the planned inputs caught a packaging difference. TP58 holds compact model files and the frozen heads. It omits encoder metadata and shares the base encoder with the need reader. This worker uses the full original encoder folders from the November 22 registration and checks each file against that inventory, including the tokenizers. The three encoders, heads, Q21 receipt, appraisal parameters and Wikipedia pair keys passed this check. The input check computed no test predictions.

[Extraction](../../r48/R46-TP270-extract.md) finished at 20:05 Pacific. Verification matched the worker and release, all 132 frozen files and the source and artifact hashes of all 12,316 recordings. The original voice decision stands.

* **TP271-wiki and TP271-multi** use the verified Spark calibration receipt `9534a419bd543929de8a194307fe91febab3696fb42565466574f87489de0aa1`. Apply the published [text protocol](GLASS_PLAN.md), including the isolated-speaker comparison. These are diagnostic directions. Preserve the feature banks for independently anchored room effects.
* **TP271-private** follows the two workstation text panels. Verify the frozen Wikipedia features against the ordered vocabulary and the prior receipt. Use the restricted opening pairs only on W. Verify both sets of saved predictions and both interval tables locally before filing privately. No private return goes into the public index.
* **TP270-basins** uses the calibrated Student mixture alone for a narrower, outcome-free check. No voice judgments, channel identities or supervised layer selection. Keep CREMA-D separate from RAVDESS. Combine song and speech for the latter and isolate every actor. Use within-actor centering offline, normalized mean WavLM layers 3 through 8 and the means and dispersions of the 22 nonlexical acoustic summaries. Fit a shared ten-dimensional basis on training actors. Compare the mixture against the continuous Student baseline in the same coordinates. Within each training partition, select among all integers from 8 through 18 by held-out actor density with split-half Hungarian cosine stability breaking ties. File the entire 6 through 24 stability curve separately. The outer test uses five actor folds and the interval resamples 2,000 sets of actor means. This description cannot qualify the joint claim, the other uncalibrated families or a live reader.
* **TP267-ext-floor** takes bounds directly from the saved pressure arrays, with no re-scoring of room choices.
* **TP272-ext-prefix** varies all future audio and words separately and together in 200 constructed streams. Compare the event bytes, two-second audio window and tokens to both the original and the truncated prefix. Require a detectable change in later events. This tests the existing research frame writer and prefix boundary only. The learned latency target remains unmeasured.
* **TP271-anchors** closes the queue with only the [CaSiNo opening comparison](GLASS_PLAN.md#independent-check-of-the-conflict-direction). Check its separate private receipt against the pinned source, features and forecasts. The other measures remain open.

## Spark

The GPU worker released its lease at 04:16 Pacific on December 27. The [ledger check](../../../../scripts/r46_reconcile.py) matched all 18,184 calls and both models’ release records. The [first-reply imbalance passed](JUDGE_CHECKS.md#verified-on-december-27). The [recorded-response comparisons](SPARK_CPU_PLAN.md) and the room sensitivity check are filed.

The [second group](JUDGE_CHECKS.md#second-verified-cpu-group) released at 05:20 Pacific and passed verification at 06:27. The [paired policy comparisons](POLICY_CONTRASTS.md) ran from 06:28 to 06:50. Both primary gains missed their bars. The matrices, both ledgers, projections and sensitivity checks passed verification. The five-slot Holm table retains both misses.

The [122B check](../../r48/R46-G86-tiebreak.md) released both leases at 12:14:29 on December 27. The [exploratory instruction split](../../r48/R46-TP268-ext-activation.md) used the saved flags and scores and finished at 12:17:31. Both passed verification and are filed.

[Generation](JUDGE_CHECKS.md#fourth-verified-cpu-group) and [blind rating](JUDGE_CHECKS.md#third-verified-blind-rating-group) passed verification through prompt 80 for each study and generator. CPU generation for 81–100 began at 18:47 Pacific. After release and verification, advance CPU generation to 101–120 and [rate only 81–100](SMALL_RATINGS.md) on the GPU. Preserve both chains separately. Keep the workstation GPU reserved.

## Before filing TP271

The [text verifier](../../../../scripts/r46_textproof.py) checks each closed block's owner, plan, receipt, all encoder batch hashes, the feature bank and each forecast file on the source host. It checks that groups stay in one fold and recomputes mean loss, paired gain and calibration error directly from saved forecasts. Two constructed tests cover the shared encoder path and reject changed chunks, logits and group assignments. No live job was evaluated by this check.
