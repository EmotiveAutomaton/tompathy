# TP275 · MultiPref comparison on the workstation

This is the workstation part of TP275-panels. Its outcome stays local until the source allows reporting. It supplies no Spark prompts. The original binding verified 41,844 judgments from 227 evaluators over 10,461 pairs in 5,323 connected groups. The [constructed checks](RATER_CONTROLS.md) tested deliberately repeated choices. Whether real histories contain enough repetitions to support the same inference is an open question.

## Population and histories

Read the original votes alongside the verified Round 46 inputs. Group connected prompt IDs, normalized prompt texts and unordered reply pairs. Order the two replies by a case and whitespace normalized digest, reversing both contrasts and preferences together. Drop identical normalized replies. Keep weak and strong preferences as one vote each, ties as half. Keep the original exclusion of conflicting votes from the same evaluator on one row. No attribute of a person other than the link between their ratings enters a fit.

Independently assign people and connected groups to five folds by the registered seed function. Predict each cell once. For each of the 25 intersections exclude both the held people and the held items from training. Use a fixed digest order of the held person's non-test presentations. Take exactly zero, eight or sixteen, reporting coverage for each. Never borrow a held menu. Repeated presentations use history slots. This measures adaptation to a sample of choices, with no assumption of chronology.

## Matched rivals

All heads share training-only root mean square scales for the 38 reply differences, identical available histories, unit vote weights and logit clipping at ±12. The population Bradley–Terry logit uses ridge 12 on the 38 differences with temperature absorbed into its slope. The one-population comparator fits a personal intercept and slope around zero and one by logistic ridge 4. For the unstructured rank-four comparator, fit training people's residual logits by ridge 12, project onto the first four right singular vectors, and fit four coefficients per new person with penalty 4.

The structured model uses the four existing tag groups N1 through N4 in the November 19 mapping and the worry coordinate as a Stress proxy. Use the mean of scaled differences within each group. Rescale the five training contrasts. On directional choices only, fit a unit-length profile with ridge 6. A repeated contrast must have an opposite display order within the same prompt, counted once. For a triangle require all three unambiguous pairwise choices and check transitivity. A duplicate record by itself is insufficient. Require at least one check, at least 60% consistent checks and over 55% accuracy leaving out whole connected groups. Use the same rule in the training and personal histories.

Select 1–8 modes on eligible training people by the calibrated spherical partition, at least three or 2% of panel membership per mode. Combine one part held profile with four parts nearest mode, normalize, and estimate a nonnegative personal slope on history with penalty 1. No shrinkage toward a common centre across modes. Without a supported mode or a reliable history give the population prediction and count the case as unresolved. If neither comparator can distinguish a minority, an equal loss from identical predictions supplies no evidence for or against preservation.

## Interpretation

Report log loss and paired reductions versus each rival with 2,000 independent draws of person and connected-group multiplicities applied jointly to saved forecasts. For supported modes smaller than the largest, show pooled recall and loss and each arm's bottom tenth of per-person recall and top tenth of loss. Without such support leave these quantities missing. Sparse histories, the order check and the use of supplied menus constrain interpretation. No diagnosis, individual classification or combined primary decision follows. The host component never counts as a separately filed study unit.
