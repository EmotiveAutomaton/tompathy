# TP287 · control for learning directions from speech

## What this checks

The [earlier control](SUPPORT.md) tested whether the support rule distinguished planted rays from smooth variation **when the coordinates were known**. A fitting algorithm could discover apparent rays in a smooth population. This additional check belongs inside TP287-cones-and-words. It redoes the full search in each synthetic world before applying the support rule. It has no access to the bank of earlier calibration answers.

Require verified extraction and the [information-loss audit](SCRUB.md) before this workstation substage. The 200 unplanted worlds and 200 planted worlds run under one counted CPU lease. Finish both sets even if a threshold can no longer be met. Apply the original limits of at most ten false calls and at least 185 recoveries. An incomplete pair of sets is unscored. If the procedure fails, withhold learned-ray and transfer claims. Only a valid rejection on real held speech can open the continuous fallback.

## Separation of training, tuning and testing

Each synthetic world has 24 training, eight tuning and 12 test speakers with 48 ticks each. Twelve independent carrier offsets are partitioned six, three and three. The smooth case has 11 full-rank normal log contrasts plus speaker and sentence offsets. The planted case places mass on one of 12 rays with a second, adjacent contribution. Five nuisance coordinates and a random orthogonal rotation hide the original basis from every candidate. The planted order is never passed to selection.

Center and scale coordinates using the training population without isotropic whitening. Use the highest third of voiced training ticks by burst magnitude with a minimum of 32 and a maximum of 512. Fit **all 24 methods at K = 6, 8, 10, 12 and 16**. Preserve failed or unrepresented candidates with their reason. Use a separate, unselected inner panel to score the mean gap between the first and second directional cosines divided by one minus the second cosine. Every candidate ray must win at least one tuning observation. Use the first maximum in the declared grid. The held partition cannot affect selection. Reorder the winning directions around a cycle by training co-activation alone. The inferred opposites have no assigned emotion names.

## Methods

The packet specifies several estimators and leaves the rest open. These 24 local implementations share one final projection onto unit directions. No algorithm receives the labels, true directions, test masks or reference draws.

| Search | Candidate estimators |
| --- | --- |
| Simplex and cone geometry | Pivoted successive projection (SPA), affine SPA, XRAY with projected nonnegative least squares, a finite split-update approximation to the SISAL volume objective, alternating simplex-constrained archetypal analysis, nonnegative factorization with simplex weights |
| Anchor selection | Farthest sum from a median-radius seed, Euclidean maximin, angular maximin, greedy log determinant of unit directions, random projection pursuit, density-weighted cover |
| Hard partitions | Euclidean means, spherical means, 80% trimmed means, medoids, geometric medians, Ward linkage |
| Soft and competing partitions | Fuzzy means, annealed soft means, common-concentration directional mixture, diagonal Gaussian mixture, opponent-inhibited fan, ring neighborhood map |

A preliminary constructed fixture exposed two repeated direction sets. The farthest-sum method now starts at a moderate radius, and the determinant criterion uses unit directions. The test compares sorted direction inner products after normalization. This checks distinct behavior on that fixture only. Count the full grid as one selection procedure, never as independent replications.

## Two continuous controls

Use all training ticks to fit log-ratio moments in a Helmert contrast basis. Reject a singular covariance. Draw 25 full-rank logistic-normal clouds and, separately, 25 smooth clouds restricted to the four principal axes of that same training covariance. Each cloud has as many rows as the evaluation sample. Both rivals keep the training mean. Neither uses the evaluation activations to estimate its distribution.

On a uniform, unselected panel of held ticks compare maximum cosine, the adjacent-to-opposite log ratio and the negative excess of simultaneous three-ray occupancy against each rival's 95th percentile. Keep quiet ticks. Use a 0.5 continuity correction on pair counts after correcting for the two adjacent directions. Require an observed void above 0.35 bits. For each difference require both a positive estimate and a positive lower limit across 2,000 whole-speaker bootstrap replicates. Recompute the joint occupancy correction in every replicate. Intervals condition on the fixed training fit and the reference draws. Preserve all three metrics and every reference statistic. These are joint requirements, with no selection by the outer test.

## What stays closed

A pass permits a held-speech test. It cannot establish discreteness of real voices, stable interpretation at K ≥ 8, benefit for a conversation partner, spoken-to-written transfer or real-time behavior. Require those checks separately. Never treat offline bidirectional features as a live causal path.
