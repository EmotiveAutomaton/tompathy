# R45-TP258-wiki-layers · Can opening turns identify which Wikipedia discussion will later contain a personal attack?

**1. Question and registration.** Can opening turns identify which Wikipedia discussion will later contain a personal attack? Compare every frozen layer with the same plain cues at six widths using pair-held predictions.

**2. Sample and exclusions.** Conversations Gone Awry, Wikipedia (Zhang et al., 2018). Two opening turns per discussion. The plain predictors are length, change in length, delay and courtesy counts. 1,714 reciprocal pairs across 3,428 discussions with 4,566 opening speaker keys, at least 2,768 per outcome. No pairs excluded. Five held pair folds. 652 keys occur in multiple folds.

**3. Calibration.** TP258-cal gave zero false calls per 100 on each null contrast and 100/100 middle-dose recoveries. Training leakage delta zero. Planted nonlinear accuracy .98 on 500 cases. Solver difference 1.39e-8 and gradient discrepancy 1.05e-10 exceed the 1e-10 reporting threshold. There were 992 same-objective numerical refinements. All 730 fold files matched their ordered hashes. Recomputed means agreed within 4.45e-15.

**4. Result.** **Description.** Every encoder’s layer average beat the plain prediction with a linear readout at rank 38 and full width. The full-width network lost to the plain reference on every encoder average. Plain log loss was .687284 nats per pair. Positive differences favor the first method.

| Encoder | Layers | Directions | Linear vs plain | Network vs plain | Network vs linear |
| --- | --- | --- | --- | --- | --- |
| minilm | 6 | 8 | 0.003234446 | 0.003196343 | -3.810358e-05 |
| minilm | 6 | 19 | 0.01050909 | 0.01043756 | -7.152437e-05 |
| minilm | 6 | 38 | 0.01171284 | 0.003509271 | -0.008203564 |
| minilm | 6 | 76 | 0.01139782 | -0.03572001 | -0.04711782 |
| minilm | 6 | 152 | 0.01149401 | -0.1079555 | -0.1194495 |
| minilm | 6 | 768 | 0.008990964 | -0.3775096 | -0.3865006 |
| base | 12 | 8 | 0.009385061 | 0.009307094 | -7.796663e-05 |
| base | 12 | 19 | 0.01945078 | 0.01963746 | 0.0001866791 |
| base | 12 | 38 | 0.02311553 | 0.01680604 | -0.006309494 |
| base | 12 | 76 | 0.01842119 | -0.02121853 | -0.03963972 |
| base | 12 | 152 | 0.01492518 | -0.09688364 | -0.1118088 |
| base | 12 | 1536 | 0.0216893 | -0.5579003 | -0.5795896 |
| qwen | 24 | 8 | 0.002078327 | 0.0008606338 | -0.001217693 |
| qwen | 24 | 19 | 0.01584835 | 0.01685517 | 0.001006819 |
| qwen | 24 | 38 | 0.0207277 | 0.01782566 | -0.002902039 |
| qwen | 24 | 76 | 0.01976778 | -0.0125602 | -0.03232798 |
| qwen | 24 | 152 | 0.0160994 | -0.0930134 | -0.1091128 |
| qwen | 24 | 1792 | 0.01789273 | -0.41463 | -0.4325227 |
| smol | 32 | 8 | 0.01050763 | 0.01055703 | 4.939858e-05 |
| smol | 32 | 19 | 0.02411671 | 0.02412501 | 8.305306e-06 |
| smol | 32 | 38 | 0.02777532 | 0.02403264 | -0.003742672 |
| smol | 32 | 76 | 0.02545333 | -0.005160617 | -0.03061395 |
| smol | 32 | 152 | 0.01798149 | -0.08312652 | -0.101108 |
| smol | 32 | 1920 | 0.02424394 | -0.4849659 | -0.5092098 |
| achievement | 24 | 8 | 0.003646123 | 0.003379099 | -0.0002670237 |
| achievement | 24 | 19 | 0.01567794 | 0.01522975 | -0.0004481829 |
| achievement | 24 | 38 | 0.02419817 | 0.0195829 | -0.004615271 |
| achievement | 24 | 76 | 0.02498702 | -0.01189877 | -0.03688579 |
| achievement | 24 | 152 | 0.02312724 | -0.08274811 | -0.1058753 |
| achievement | 24 | 2048 | 0.02582829 | -0.5137 | -0.5395283 |
| affiliation | 24 | 8 | 0.007655332 | 0.007500692 | -0.0001546398 |
| affiliation | 24 | 19 | 0.01779492 | 0.01769181 | -0.0001031127 |
| affiliation | 24 | 38 | 0.02314941 | 0.01742476 | -0.00572465 |
| affiliation | 24 | 76 | 0.02293594 | -0.01424238 | -0.03717832 |
| affiliation | 24 | 152 | 0.02157107 | -0.09027149 | -0.1118426 |
| affiliation | 24 | 2048 | 0.02631123 | -0.5307513 | -0.5570625 |
| power | 24 | 8 | 0.01069938 | 0.009360585 | -0.001338796 |
| power | 24 | 19 | 0.01960387 | 0.01974132 | 0.0001374566 |
| power | 24 | 38 | 0.0264552 | 0.02186804 | -0.004587164 |
| power | 24 | 76 | 0.02474191 | -0.01149131 | -0.03623323 |
| power | 24 | 152 | 0.02233057 | -0.0858307 | -0.1081613 |
| power | 24 | 2048 | 0.02826002 | -0.4712683 | -0.4995283 |

**5. Competing explanations.** Each row averages paired log likelihood differences over all layers at that width. The largest width per encoder is its full input. Penalties were chosen within training. All 146 layers, 2,000-draw pointwise paired 95% intervals for every width and the two decoder scores are in the linked aggregate. No best-layer selection.

**6. Engine decision.** Keep these layer summaries descriptive. Rank 38 measures 38 learned directions. It does not supply all 38 theory scores. Test speaker recurrence and prediction confidence separately.

**7. Scope.** The split holds out matched pairs. Recurring speakers, same-source targets and missing transfer data limit any interpretation beyond this forum.

[TP258-wiki-layers.json](../../../docs/exchange/r45/dec23a/results/TP258-wiki-layers.json) · [REGISTRATION.md](../../../docs/exchange/r45/dec23a/REGISTRATION.md) · [GPT_PREFLIGHT_REVIEW.md](../../../docs/exchange/r45/dec23a/GPT_PREFLIGHT_REVIEW.md) · [Report builder](../../../scripts/r48_reports.py)
