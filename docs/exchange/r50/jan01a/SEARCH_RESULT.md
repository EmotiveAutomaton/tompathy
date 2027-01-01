# TP292-cal · recovery after searching for the directions

**1. Question and registration.** Does the support test survive a full direction search without being given the answer? The [blinded search plan](SEARCH_CONTROL.md) specifies a supplemental check inside [TP292-cal](../../r48/R50-TP292-cal.md).

**2. Sample and exclusions.** Each latent dimension has three synthetic banks of 200, with separate training, tuning and test speakers and independent carrier offsets. Excluded engineering fixtures 479–481 supplied no test panels.

**3. Calibration.** Search nine sizes with nine direction fits and one separate topology calculation per size. Estimate both references from training and score all held ticks. Require at least 185 planted recoveries per 200, no more than ten false calls per null and at most 18 combined within each dimension.

**4. Result.** **Passed.** All 1,200 saved panel hashes, the frozen operator set, native exit and both lease releases were verified. Runtime was 625.8 seconds on one workstation CPU thread.

| Latent directions | Full null | Four factors plus residual | Planted support | Chosen count matches truth |
| --- | ---: | ---: | ---: | ---: |
| 10 | 0/200 | 0/200 | 190/200 | 190/200 |
| 13 | 0/200 | 0/200 | 193/200 | 193/200 |

With ten planted directions the remaining choices were eleven (7), twelve (2) and sixteen (1). With thirteen they were fourteen (6) and sixteen (1). The two right-hand columns are separate marginal counts.

**5. Competing explanations.** The construction matches energy between single and paired sources and uses a random compatibility graph. Different mixtures, noise or source power in speech could change the result. The known-coordinate test recovered 200/200 in each bank.

**6. Engine decision.** Retain this test alongside the original coordinate check. Apply the same search and both references to speech only after the Stage 1 seal.

**7. Scope.** This tests synthetic recovery. Neither the number of channels in human speech nor an interpretation of any particular direction has been established.

[Aggregate receipt](SEARCH_CONTROL.json) · [Code](../../../../scripts/r50_discovery.py)
