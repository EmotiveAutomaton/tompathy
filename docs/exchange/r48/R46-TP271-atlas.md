# R46-TP271-atlas · Can seven encoders reconstruct the 43 reference scores on matched Wikipedia openings?

**1. Question and registration.** Can seven encoders reconstruct the 43 reference scores on matched Wikipedia openings? A positive fraction indicates reconstruction above a zero-difference prediction. Compare the registered layers descriptively.

**2. Sample and exclusions.** Conversations Gone Awry, Wikipedia. Compare two-turn mean differences from the frozen 64-token encoder bank with the fixed model readings using up to 384 tokens per turn. No later attack labels enter this comparison. 1,714 pairs in five original folds. The 445-pair sensitivity uses speakers present in only one pair, refitting all folds. These panels overlap. The table gives final layers. The linked aggregate keeps all 146 depths.

**3. Calibration.** Known-target, symmetric null, held-score isolation, pair reversal and direct-solve controls passed. Tune a separate ridge penalty per coordinate using the four outer training folds in turn, then refit on all four. Use 2,000 paired resamples of held pairs per panel with fixed predictions. No depth selection or hypothesis test.

**4. Result.** **Description.** At the final layer, the fraction of squared error removed for the five room scores ranged from +0.2494 to +0.7807 (7 encoders) across all pairs and +0.1560 to +0.6541 (7 encoders) across isolated pairs.

| Encoder | Depth | Pairs | 38 solo scores (95% interval) | 5 room scores (95% interval) |
| --- | --- | --- | --- | --- |
| MiniLM | 6 | All | +0.50289 [+0.49150, +0.51428] | +0.78073 [+0.76902, +0.79203] |
| MiniLM | 6 | Isolated | +0.34444 [+0.32396, +0.36507] | +0.65405 [+0.62705, +0.68053] |
| Base | 12 | All | +0.27768 [+0.26794, +0.28735] | +0.45431 [+0.43745, +0.47189] |
| Base | 12 | Isolated | +0.18866 [+0.17073, +0.20694] | +0.34917 [+0.31850, +0.37812] |
| Qwen | 24 | All | +0.18777 [+0.17848, +0.19635] | +0.29901 [+0.27970, +0.31763] |
| Qwen | 24 | Isolated | +0.11970 [+0.10530, +0.13543] | +0.18705 [+0.14626, +0.22504] |
| Smol | 32 | All | +0.19393 [+0.18449, +0.20264] | +0.30314 [+0.28443, +0.32178] |
| Smol | 32 | Isolated | +0.12570 [+0.11115, +0.14175] | +0.15601 [+0.11687, +0.19411] |
| Achievement | 24 | All | +0.16250 [+0.15330, +0.17175] | +0.24936 [+0.22970, +0.27003] |
| Achievement | 24 | Isolated | +0.10705 [+0.09233, +0.12243] | +0.16648 [+0.12789, +0.20033] |
| Affiliation | 24 | All | +0.16381 [+0.15455, +0.17321] | +0.25307 [+0.23252, +0.27325] |
| Affiliation | 24 | Isolated | +0.10142 [+0.08632, +0.11719] | +0.15897 [+0.12033, +0.19435] |
| Power | 24 | All | +0.17162 [+0.16231, +0.18048] | +0.26380 [+0.24421, +0.28396] |
| Power | 24 | Isolated | +0.10967 [+0.09360, +0.12530] | +0.17509 [+0.13590, +0.21149] |

**5. Competing explanations.** Predict zero difference as the rival. For each score divide held errors and targets by the training root mean square of the target before summing squares within a family. A negative fraction means zero predicted the differences better. MiniLM shares the reference representation. Token limits and shared training lineage may affect reconstruction.

**6. Engine decision.** Retain the depth profiles as a description of the representations. Keep the independent room test and the five primary decisions separate.

**7. Scope.** There are 652 speaker keys shared across folds in the larger panel. Intervals are pointwise, conditional on the fitted predictions. No population inference about writers or validation of a psychological measure follows.

[TP271-atlas.json](../../../docs/exchange/r46/dec26a/results/TP271-atlas.json) · [REGISTRATION.md](../../../docs/exchange/r46/dec26a/REGISTRATION.md) · [GPT_PREFLIGHT_REVIEW.md](../../../docs/exchange/r46/dec26a/GPT_PREFLIGHT_REVIEW.md) · [Report builder](../../../scripts/r48_reports.py)
