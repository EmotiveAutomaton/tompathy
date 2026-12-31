# TP287 · does the shape survive on unselected speech?

This is the support phase of TP287-cones-and-words. Fix these choices before the learned calibration and before reading any of its held speech. The primary question concerns spontaneous speech in Seamless. Repeated studio sentences and wordless vocalizations give separate comparisons. A success on an acted recording cannot rescue the spontaneous comparison.

## Entry and calibration

Require the workstation worker, the signed extraction of 23,197 recordings, its complete file verification, the two earlier passing synthetic controls, the stranger control receipt and the [four-way audit](SCRUB.md) with its movement companion. A stranger-control miss closes partner prediction. It leaves the geometry question open.

Repeat the entire direction search in each of the 200 null and 200 planted worlds specified in [the search protocol](DISCOVERY.md). Verify all 400 records, both sets of reference clouds, the selected candidate and the aggregate counts from disk. A failed or incomplete bank allows no empirical direction search and no fallback to continuous density. The constructed worlds enter at the 16-coordinate input to the search. They test selection and the decision rule. They cannot demonstrate that the acoustic transform preserves emotion.

## Which observations count

1. Use the original 27 connected components and 481 first-person sides in Seamless. Keep component folds unchanged. Score CREMA-D and SUBESCO separately on all five actor folds crossed with both held script halves. Score VIVAE by actor without scripts. Keep TESS external. The two RAVDESS scripts cannot support three separate script roles. The paired vocalizations are outside this four-source comparison.
2. For held fold f use fold (f + 1) modulo five for tuning and the other three for fitting. For acted speech exclude the held scripts from both earlier roles and reserve a seeded third of the remaining scripts, at least one, for tuning only. Check disjointness of both actor and carrier keys.
3. Before consulting acoustics, freeze the addresses of up to 96 distinct complete quarter seconds per component in each role. Draw uniformly without replacement over that component's eligible time. Keep silence and unvoiced periods. Use all complete ticks of shorter components. Reuse the same cached measurements for repeated addresses across fits. No actor reweighting based on occupancy or post-hoc thinning.
4. Fit the lower 128 principal directions of L2–L5 and upper 32 of L8–L11 on training ticks only. Impute missing F1–F3 with training medians. Erase covariance of the lower coordinates with the upper coordinates and formants using the training Ledoit–Wolf metric. Require maximum absolute residual covariance below 1e−6. Retain 16 training principal directions without whitening. Apply the same affine map and feature scales to tuning and evaluation.
5. Restrict peak selection to voiced training ticks. Search all 120 combinations by the previously recorded tuning rule. Save the selected map and every held distribution privately and replay projections to absolute tolerance 1e−12. Preserve each comparison's K and method. No label matching across fits. If a fold lacks usable training support or two evaluation components, report the source as incomplete. Integrity failures stop the calculation.

## Comparisons and next step

For each fold retain the three observed statistics, both sets of 25 cloud statistics, and the differences from their respective 95th percentiles. The statistics are maximum cosine, adjacent versus opposite occupancy in bits, and the negative excess of simultaneous occupancy on three or more rays. Average fold statistics in proportion to the number of held components. In a scripted source give each half equal weight and use the same whole-actor bootstrap draw for the two halves. Use 2,000 draws within folds, independently across folds, recomputing occupancy corrections. Intervals condition on the fixed training fits and reference clouds. Report the largest of the six centered one-sided comparison probabilities. This quantity alone cannot seal the primary.

* **Supported.** Require observed void above 0.35 bits and positive estimates and lower 95% limits on all three statistics against each rival. Separately show whether every fit selected at least eight directions. Size alone cannot show stable emotional labels.
* **Evidence against discrete support.** Require the upper 95% limit on maximum cosine relative to the full-rank reference median to be below zero. This directional check asks whether held ticks are less ray-like than typical continuous draws. A missed superiority threshold alone does not establish this.
* **Unresolved.** All other complete outcomes are inconclusive. State missing evidence separately and keep the projection closed.

Only the verified Seamless result determines the projection route. A support result allows testing a discrete target. Evidence against allows testing a continuous target. Require a separate release and verified receipt for that decision before any distillation, preserve the support receipt and append any projection evidence to the same unit. Keep the offline representation, the causal HUD measurement and the partner test distinct. No serving defaults, model promotion or primary verdict follow from this phase.
