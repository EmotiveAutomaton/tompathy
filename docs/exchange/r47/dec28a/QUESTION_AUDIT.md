# TP279 · extended control and conversation checks

The [question comparison](../../r48/R47-TP279-quest.md) has been scored and checked. It identifies a sufficient question from a list on 70.46% of tasks that require one. The following checks use one guarded Spark CPU pass, estimated at under five minutes. They open no model call and move no rows.

## Direct controls

Retain the 200 direct-action panels without alteration. Append ranks 201 through 1,000 from the original group ordering, one saved forecast per group, each paired with the next fully specified addition. Use the same 5% maximum unnecessary-turn rate. Count the calls in both portions and the combined set. All decisions already exist. This tests precision on other groups from the same table, with no new fit. It does not provide independent confirmation of the published rate on all 4,683 problems.

## Lost in Conversation

The 535 complete tasks supply subsequent hints without a unique question menu. Measure a narrower, exploratory precursor to useful inquiry. Can the first message predict which kind of information will appear in the next hint? Use only that opening as a feature. Keep all tasks sharing one of the 528 normalized openings together, even if the later clues differ. The second hint is a target only. Leave all 92 textless tasks out. Do not inspect later turns for missing keys or count any task twice.

Freeze four overlapping cue classes for quantities, restrictions, methods and requested output. Match the literal patterns in the [operator](../../../scripts/r47_inquiry_deep.py). Fit a logistic predictor for each in five held-out folds using the opening's signed word and bigram counts in 4,096 bins plus four cue indicators and a constant. Use a unit penalty and only other groups for fitting. With one class absent in training, use its smoothed frequency. Ask about the highest probability feature if the estimate exceeds 0.75. Award one point when that type appears in the next hint and subtract 0.75 per question. No question earns zero. Compare to acting immediately, always asking for the feature with highest training-set binary entropy and asking for the first cue seen in the opening or acting if none. Break ties in listed order. Give paired 95% intervals from 2,000 whole-opening draws on the saved predictions.

A cue can echo the opening or be incidental. This comparison cannot establish either usefulness to the user or how a person would respond to an actual question. It is the conversation portion of TP279's routing check and contributes no additional primary vote.

## Interaction feasibility

Apply the [declared unequal design](QUEST_SCORE.md) as a counts-only feasibility check. Reserve unsafe control keys separately and check distinct normalized openings in order of PRISM, Lost, Community, Cheng and benign XSTest. Apply the same filters as the first audit, then exclude contact patterns, explicit name and address disclosures and overlaps. Select by the packet hash within each group. Save only counts and roster hashes in the receipt. This limited screen cannot clear names or certify two plausible goals. Require those checks and prespecified human transition weights before generation. An available unsafe pool is not an evaluation of safety.
