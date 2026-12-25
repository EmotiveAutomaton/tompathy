# R45-TP258-wiki-audit · Are opening pairs matched and disjoint by speaker across folds?

**1. Question and registration.** Are opening pairs matched and disjoint by speaker across folds? Keep each reciprocal pair in one fold and report any repeated speakers.

**2. Sample and exclusions.** Conversations Gone Awry, Wikipedia (Zhang et al., 2018). Ordered opening exchange. TP258-wiki-audit independently checked the input and all batch pins. 3,428 conversations in 1,714 matched pairs with 4,566 distinct opening speaker keys. At least 2,768 keys on each outcome. The unit is a pair.

**3. Calibration.** TP258-cal recorded 0/100 null calls on both contrasts and 100/100 medium recoveries. No outcome model in this inventory. Exact counts have no sampling interval.

**4. Result.** **Description.** All 1,714 pairs have complementary labels. Of 4,566 opening speaker keys, 652 occur in more than one fold.

| Pair fold | Pairs |
| --- | --- |
| 1 | 370 |
| 2 | 332 |
| 3 | 341 |
| 4 | 319 |
| 5 | 352 |

**5. Competing explanations.** Reconstructed the two turns in order and verified all file hashes, dimensions, manifests, IDs, finite values and order before binding targets.

**6. Engine decision.** Preserve the paired split and complete response-delay field. Interpret only held conversations.

**7. Scope.** Speaker overlap prevents a claim of generalization to unseen speakers.

[TP258-wiki-audit.json](../../../docs/exchange/r45/dec23a/results/TP258-wiki-audit.json) · [REGISTRATION.md](../../../docs/exchange/r45/dec23a/REGISTRATION.md) · [GPT_PREFLIGHT_REVIEW.md](../../../docs/exchange/r45/dec23a/GPT_PREFLIGHT_REVIEW.md) · [Report builder](../../../scripts/r48_reports.py)
