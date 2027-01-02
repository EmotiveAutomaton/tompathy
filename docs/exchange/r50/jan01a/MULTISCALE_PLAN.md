# TP297-limb-W1 · What persists when we change the clock?

January 2, 2027 · Workstation diagnostic registered before measurement. This is the missed-result branch of [TP292](SPEECH_MARGINS.md). Its synthetic gate passed, the real primary went against discreteness and the speaker sensitivity is filed. Its dependencies are local. No pending preference judgment, negotiation roster or projection is an input. Keep the five primary tests and the unavailable live projection unchanged.

## Four clocks

Reuse the signed TP287 feature bank in place and the 55 frozen TP292 outer maps. Check each source file, the held addresses and the original quarter projection. Cover all 2,361,086 held quarters once, including song as a separate panel. Keep the other 21,620 quarters (TESS) as external word transfer only. Apply the first frozen CREMA-D map (fold 0, script half 0) to TESS without fitting or picking a map on those data. Group TESS by word. This cannot support inferences to new speakers.

Use both 10 and 13 directions. For 125 ms, project the saved halves with their original quarter centering and real frame support. For 250 ms, keep the archived quarter coordinates. For 500 and 1,000 ms, average consecutive complete quarters within recordings. Never pad tails, borrow the next recording, or bridge the eight-second encoder reset. Use the same frozen training mean, scale and directions at every resolution. There is no new extraction or search.

Measure the fraction of adjacent windows whose highest scoring direction repeats. Subtract the exact expected agreement from permuting labels within the same recording and eight-second section without replacement. Weight by the number of eligible comparisons. Short windows also have short lags. As a check compare the first subwindow of consecutive **complete seconds** at a constant one-second lag, using the same second pairs at every scale. Show departure from the within-section permutation at each scale, with 2,000 resamples of whole original groups, merging script halves before resampling. Do not construe persistence of a contextual encoder as evidence for a discrete emotional state.

## Acoustic profiles

At 250 ms retain the previous strict activation threshold above .15. Record exact singletons, exact unordered pairs, no active direction and three or more. Separately record every pair's simultaneous activity including larger sets. Zero coactivity is an observed empty cell. Count how many empty cells had an independence expectation of at least five quarters given the chart marginals. This is descriptive, without an inhibition test. Directions have no independent orientation to PLAY, FEAR, RAGE, CARE, LUST, SEEKING or DISGUST. Do not name a direction after a label or align fold-local numbers. Keep complete numerical profiles locally and report aggregates across like types.

Profile mean pitch change in Hz when voiced at both ticks, change in RMS level in dB, low-to-high band power ratio in dB as a tilt proxy, and Euclidean F1–F3 velocity in Hz/s when all three formants are present at both ticks. Use the six saved 40 ms frames per quarter, RMS from first and second moments, floor RMS at 1e−6 and band power at 1e−12. Count each valid denominator. For speech rate use only quarters belonging to exactly one already matched Seamless segment, with the saved whole-turn token count divided by duration. No imputation from the empty pace channel. Local occupancy and pitch summaries carry no speaker identity outside the workstation.

## Two vocal predictions

For V4_128 compare DISGUST minus neutral in log RMS within actor and sentence on SUBESCO, and within actor, statement and repetition at normal intensity in RAVDESS speech. Average repeated rows within each cell, then matched differences within actor. For VIVAE count explicit disgust, gag or retch labels only. Without those labels the cross-context contrast is unavailable. A high-energy pain or fear burst cannot fill it.

For V4_172 compare normal-intensity RAVDESS HAPPY minus CALM under the same pairing. Report RMS difference and overlap of clip-level RMS distributions (shared mass in fixed 2 dB bins anchored at zero). One clip's RMS is the square root of mean squared frame RMS over complete quarters. Bootstrap 2,000 whole actors for paired mean differences and overlap. No bar or claim of equivalence. Report incomplete cells and exclusions. Use only task labels and grouping metadata, no demographic fields, text, audio decoding, model inference, new fit or deployment.

The expected cost is one serial pass over the saved features on one counted, below-normal CPU thread. Save every completed chart atomically. Do not run another workstation scorer alongside it.
