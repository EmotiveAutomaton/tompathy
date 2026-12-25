# Conditional conversation transfer · December 25

This is preparation for the forum component of [TP258](REGISTRATION.md). It contributes no new primary decision. Only the original [Cornell CGA-CMV](https://convokit.cornell.edu/documentation/awry_cmv.html) release could supply the target. The larger edition and Winning Arguments answer different questions. The original [Wikipedia pair audit](../../r48/R45-TP258-wiki-audit.md) and all source controls stay on file.

The forum question is whether adding an orthogonal residual to the 38 frozen scores generalizes across two definitions of derailment. Compare the pair where a later attack was annotated on Wikipedia with the pair where a later reply was removed for a Rule 2 violation on CMV. The estimand is transfer of a decision rule across these settings. Moderation decisions and attack annotations can differ.

## Admission

Require an explicit local release and exact archive and manifest pins. An inventory listing, a file hash or a software license alone does not authorize an analysis of comments. Use no profile, popularity, social category, summary or moderation field as a predictor. Use only two distinct-speaker opening replies before the last comment, with nonempty text and a reciprocal matched pair. Keep pair identifiers and contributor group keys local. Count and exclude malformed, incomplete or noncomplementary pairs. Require at least eleven distinct speakers in every released cell. Do not pool pair data with the single connected ICSI meeting network.

## Check before real labels

Fit in both directions. Compare the hybrid to the full frozen MiniLM representation first. Also show the score-only arm, a rank-38 arm and simple text counts. Use matched differences with a reversal copy in the source fit only. Group all versions of a pair, select regularization on a source-only split, refit on the source, and evaluate once in the other forum. Check how perturbing the RAGE coordinate changes a forecast with residual held fixed, and after recomputing that residual. These perturbations describe a model.

The [conditional operator](../../../../scripts/r45_awry_transfer.py) must give zero gain on equal forecasts, recover a planted signal above 80%, reverse signs on swapped pairs, preserve source selection under changed target features and reproduce the fixed-residual shift. Once admitted, resample 2,000 whole test pairs per direction with forecasts held fixed. Repeated contributors limit the interpretation of pair-level intervals. Preserve both directions separately. Leave the protected joint transfer decision and original filing unchanged.
