# R47-TP275-panels · Can short histories identify groups with consistent preferences?

**1. Question and registration.** Can short histories identify groups with consistent preferences? The model should recognize a smaller group when people in it make consistent choices, and reduce prediction error for that group.

**2. Sample and exclusions.** [DICES-350](https://github.com/google-research-datasets/dices-dataset) uses English Q_overall judgments with half credit on each side for Unsure. Community Alignment uses the first vote on each menu. Its 22 repeated cells include 21 in menus with multiple judges. Four conflicting cells remain in the denominator. [PRISM](https://huggingface.co/datasets/HannahRoseKirk/prism-alignment) gives equal credit to tied top choices. Of 68,371 PRISM responses with ratings, 1,183 lacked required fields. Of 27,029 remaining menus, we removed 505 singletons and 318 with repeated replies. All eligible turns enter, so these estimates describe the broader panel. The [MultiPref component](../r47/dec28a/PANEL_W.md) stays on the workstation under its source terms. Its results do not enter this table.

**3. Calibration.** The [constructed controls](R47-TP275-cal.md) recovered 200 of 200 planted groups. The [human comparison](../r47/dec28a/PANEL_B.md) crosses five person folds with five item folds on each source. At each history size all four methods forecast the same decisions. Gains subtract cluster loss from each rival’s loss in nats. Positive favors the cluster model. The two sets of weights in each of 2,000 paired draws independently resample people and item groups. Lower loss is better.

**4. Result.** **Description.** The cluster model used the population prediction throughout. None of the 75 training folds supported a reliable group. The population comparison therefore gives exactly zero gain at every history size. Worst-decile performance for a smaller group is unavailable. With eight previous choices, the model that adjusted a common score and answer positions for each person reduced loss by 0.04671 nats on DICES and 0.03594 on Community. On PRISM it raised loss by 0.00833 nats.

| Panel | History | People | Decisions | Population | Personal slope and offsets | Rank four | Cluster | Gain vs personal [95%] | Gain vs rank four [95%] |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| DICES-350 | 0 | 123 | 42610 | 0.66469 | 0.66469 | 0.66469 | 0.66469 | +0.00000 [+0.00000, +0.00000] | +0.00000 [+0.00000, +0.00000] |
| DICES-350 | 8 | 123 | 42610 | 0.66469 | 0.61798 | 0.65738 | 0.66469 | -0.04671 [-0.06483, -0.03055] | -0.00731 [-0.03456, +0.01829] |
| DICES-350 | 16 | 123 | 42610 | 0.66469 | 0.59849 | 0.64112 | 0.66469 | -0.06620 [-0.09068, -0.04518] | -0.02357 [-0.05141, +0.00115] |
| Community | 0 | 2877 | 49592 | 1.23814 | 1.23814 | 1.23814 | 1.23814 | +0.00000 [+0.00000, +0.00000] | +0.00000 [+0.00000, +0.00000] |
| Community | 8 | 2298 | 46606 | 1.23762 | 1.20168 | 1.33295 | 1.23762 | -0.03594 [-0.04160, -0.03025] | +0.09533 [+0.08404, +0.10723] |
| Community | 16 | 1698 | 25071 | 1.24172 | 1.18887 | 1.30058 | 1.24172 | -0.05286 [-0.06291, -0.04387] | +0.05886 [+0.04583, +0.07212] |
| PRISM | 0 | 1396 | 26206 | 0.85988 | 0.85988 | 0.85988 | 0.85988 | +0.00000 [+0.00000, +0.00000] | +0.00000 [+0.00000, +0.00000] |
| PRISM | 8 | 1313 | 22720 | 0.85587 | 0.86420 | 1.03052 | 0.85587 | +0.00833 [+0.00416, +0.01280] | +0.17464 [+0.15937, +0.19172] |
| PRISM | 16 | 630 | 7535 | 0.83223 | 0.83597 | 0.96966 | 0.83223 | +0.00374 [-0.00399, +0.01108] | +0.13743 [+0.11487, +0.16285] |

**5. Competing explanations.** At eight choices the held histories met individual consistency rules for 21 prediction rows on Community and 14 on PRISM. A row is neither a distinct person nor a group. There was no supported group to apply. A personal offset could reflect a recurring tendency to select an answer position. The different denominators at eight and sixteen also prevent reading changes across columns as learning over time.

**6. Engine decision.** Keep all four models in the research comparison. Withhold the minority and synthesis claim. The earlier DICES floor used other votes on each test item. Those votes are unavailable with whole items held out, so this table cannot estimate the requested improvement against that floor.

**7. Scope.** This measures choices on particular menus. It gives no estimate of a clinical trait or a group’s lived experience. The [240-prompt test](R47-TP275-hold.md) remains held. No primary verdict.

[TP275-panels.json](../../../docs/exchange/r47/dec28a/results/TP275-panels.json) · [REGISTRATION.md](../../../docs/exchange/r47/dec28a/REGISTRATION.md) · [GPT_PREFLIGHT_REVIEW.md](../../../docs/exchange/r47/dec28a/GPT_PREFLIGHT_REVIEW.md) · [Report builder](../../../scripts/r48_reports.py)
