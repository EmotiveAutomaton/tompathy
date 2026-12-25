# R45-TP258-ext-menus · Can the 38 scores predict disagreement about a menu of four replies?

**1. Question and registration.** Can the 38 scores predict disagreement about a menu of four replies? Following the DICES result, test whether variation in scores across answers improves prediction on a different task.

**2. Sample and exclusions.** [Community Alignment](https://huggingface.co/datasets/facebook/community-alignment-dataset), Meta and the Community Alignment authors, CC BY 4.0. We derived blinded menu features and a comparison of two first-turn choices per menu from the local R47 projection. Of 2,928 eligible first-turn menus, 350 were selected in seeded order. Across 1,400 replies and 700 distinct raters, no retained menu shared a rater or normalized prompt or reply with another retained menu. Five folds held out whole menus. All released groups clear 11 raters.

**3. Calibration.** All 38 scores varied. The largest discrepancy for single versus batch input was 5.6e-16. One constructed null gave no gain and one plant gave .36608 nats. Verified rater exclusion, duplicate handling, selection stability under changed votes and order invariance. The comparison required .005 nats and a positive lower bound. Intervals use 2,000 paired whole-menu draws with forecasts fixed.

**4. Result.** **Description.** Two independent raters differed on 54.86% of selected menus. Adding score means and spreads to length and punctuation missed the descriptive improvement threshold.

| Model | Loss in nats | Gain in nats | 95% low | 95% high |
| --- | --- | --- | --- | --- |
| Simple | 0.6822518 | — | — | — |
| Simple plus 38 | 0.8880755 | -0.2058237 | -0.3374083 | -0.0994776 |

**5. Competing explanations.** Raters chose between complete menus. The models used only the four answers. Selecting disjoint raters and texts changes which menus contribute.

**6. Engine decision.** This verifies the second Spark branch. MultiPref has separate hosting and model requirements. The five original decisions stand.

**7. Scope.** This comparison cannot identify individual motives or isolate the effect of the higher disagreement rate across datasets.

[TP258-ext-menus.json](../../../docs/exchange/r45/dec23a/results/TP258-ext-menus.json) · [REGISTRATION.md](../../../docs/exchange/r45/dec23a/REGISTRATION.md) · [GPT_PREFLIGHT_REVIEW.md](../../../docs/exchange/r45/dec23a/GPT_PREFLIGHT_REVIEW.md) · [MENU_TRANSFER_PLAN.md](../../../docs/exchange/r45/dec23a/MENU_TRANSFER_PLAN.md) · [r45_tp258_ext_menus.py](../../../scripts/r45_tp258_ext_menus.py) · [r45_frozen38.py](../../../scripts/r45_frozen38.py) · [r45_tp258_ext_dices.py](../../../scripts/r45_tp258_ext_dices.py) · [Report builder](../../../scripts/r48_reports.py)
