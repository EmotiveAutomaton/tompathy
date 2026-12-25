# R45-TP258-layers · Do the 38 scores add predictive value across MiniLM layers?

**1. Question and registration.** Do the 38 scores add predictive value across MiniLM layers? A useful score decomposition would improve on the direct classifier. Report the full grid without selecting a test-fold winner.

**2. Sample and exclusions.** Winning Arguments (Tan et al., 2016). Same frozen MiniLM batch order, 38 scores and outer thread folds as TP258-in-domain. 6,369 replies by 3,901 writers in 1,418 threads. Both outcomes have at least 11 writers. Six layers, six ranks, two classifier families, five outer folds.

**3. Calibration.** 2,000 paired whole-thread draws. Nested penalties. Constructed nonlinear accuracy 490/500, directional error 9.93e-11, training leakage check zero. Solver discrepancies 5.18e-9 and 1.39e-8 exceed 1e-10 and remain below 1e-6. Eight fallback fits cleared 1e-8 on the original objective. All 30 archives verified including the nine retained folds.

**4. Result.** **Description.** At full width none of the twelve comparisons had a positive lower bound. The six linear gains were negative and every linear interval included zero. Nonlinear estimates were negative on layers 2 through 6. The complete grid of 378 contrasts and all probe intervals are in the aggregate.

| Layer | Full linear gain [95%] | Full nonlinear gain [95%] | Channels R² | Needs R² |
| --- | --- | --- | --- | --- |
| 1 | -0.000864 [-0.002252, 0.000488] | 0.000579 [-0.005353, 0.006694] | 0.195 | 0.3486 |
| 2 | -0.000405 [-0.001911, 0.001121] | -0.003183 [-0.009423, 0.003264] | 0.1956 | 0.3491 |
| 3 | -0.000450 [-0.002011, 0.001050] | -0.006313 [-0.012108, -0.000504] | 0.2089 | 0.3708 |
| 4 | -0.000206 [-0.001713, 0.001389] | -0.004770 [-0.010554, 0.000709] | 0.2326 | 0.4086 |
| 5 | -0.000578 [-0.001967, 0.000917] | -0.009198 [-0.015033, -0.003334] | 0.313 | 0.4914 |
| 6 | -0.000424 [-0.001378, 0.000535] | -0.006737 [-0.013214, -0.000018] | 0.5241 | 0.7588 |

**5. Competing explanations.** Held log likelihood in nats per reply for 38 scores plus their orthogonal residual minus the direct embedding at the same rank. The score and embedding paths share inputs. Readout measures recovery of model scores, with errors normalized against training means.

**6. Engine decision.** Preserve every rank and both classifier families. Keep the original residual mining gate closed.

**7. Scope.** Pointwise intervals across a grid cannot identify a winning layer. Same-thread clustering permits a writer to recur. This is a within-corpus description. No cross-corpus or psychological claim.

[TP258-layers.json](../../../docs/exchange/r45/dec23a/results/TP258-layers.json) · [REGISTRATION.md](../../../docs/exchange/r45/dec23a/REGISTRATION.md) · [GPT_PREFLIGHT_REVIEW.md](../../../docs/exchange/r45/dec23a/GPT_PREFLIGHT_REVIEW.md) · [Report builder](../../../scripts/r48_reports.py)
