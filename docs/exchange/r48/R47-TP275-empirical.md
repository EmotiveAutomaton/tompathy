# R47-TP275-empirical · Did people directly compare a revision with the answer it changed?

**1. Question and registration.** Did people directly compare a revision with the answer it changed? An observed remedy for conflicting preferences requires evidence for the same original, the criticism and the revision.

**2. Sample and exclusions.** NVIDIA [HelpSteer3](https://huggingface.co/datasets/nvidia/HelpSteer3), CC BY 4.0, from the staged preference, feedback, edit and edit-quality files. The [annotation methods](https://arxiv.org/abs/2503.04378) distinguish following feedback from general improvement. Training had 13,740 edits with 4,810 repeated combinations of context, original, feedback and revision. Validation had 721 edits with 19 repeats. We kept one copy of each combination within each split. The separate quality tables had 3,111 and 163 pairs. The [Habermas tables](R47-TP275-hold.md) lack drafts.

**3. Calibration.** The [exact joins](../r47/dec28a/EDIT_LINKS.md) require both answers in one comparison. Positive means the second response won before orienting to the edit. The narrower rows require an identical ordered feedback list in the separate feedback table. Four constructed checks covered reversals, missing votes, wrong critiques, duplicates and conflicts. A second implementation checked all eight source files and 9,632 distinct edits.

**4. Result.** **Description.** Only 3 training pairs and no validation pair had a direct comparison. All nine votes favored the revision, across just three contexts. None of those comparisons linked the same feedback. No complete three-way comparison was available. Good and bad below indicate how faithfully a revision followed the supplied instructions. Unlinked means no matching quality label.

| Split | Scope | Edits | Good | Bad | Unlinked | Direct pairs | Edit wins | Ties | Losses |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| train | All | 8930 | 1893 | 0 | 7037 | 3 | 9 | 0 | 0 |
| train | Same feedback | 732 | 4 | 0 | 728 | 0 | 0 | 0 | 0 |
| validation | All | 702 | 7 | 0 | 695 | 0 | 0 | 0 | 0 |
| validation | Same feedback | 7 | 0 | 0 | 7 | 0 | 0 | 0 | 0 |

**5. Competing explanations.** The original and revision appeared somewhere in the training preferences for 223 edit rows. Other responses served as the opponent in most cases. All 1,893 matched training quality labels and seven validation labels favored the supplied edit by construction of these linked tables. The training context average is 1.00 [1.00, 1.00] across 1,850 contexts in 2,000 resamples. The other nonempty groups have fewer than eleven contexts. No interval is given for them.

**6. Engine decision.** Keep the observed labels as evidence about coverage. Withhold the comparison of competing compromises and the worst-standpoint claim. The [active trial](R47-TP275-hold.md) remains held.

**7. Scope.** Presence in both files cannot establish a head-to-head win. Selection into the edit table makes the perfect overlap score uninformative about a new system’s performance. No model generated a revision here.

[TP275-empirical.json](../../../docs/exchange/r47/dec28a/results/TP275-empirical.json) · [REGISTRATION.md](../../../docs/exchange/r47/dec28a/REGISTRATION.md) · [GPT_PREFLIGHT_REVIEW.md](../../../docs/exchange/r47/dec28a/GPT_PREFLIGHT_REVIEW.md) · [Report builder](../../../scripts/r48_reports.py)
