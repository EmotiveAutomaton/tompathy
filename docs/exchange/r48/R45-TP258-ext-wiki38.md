# R45-TP258-ext-wiki38 · Do 38 scores plus residuals improve prediction of later Wikipedia attacks?

**1. Question and registration.** Do 38 scores plus residuals improve prediction of later Wikipedia attacks? Use .005 nats and a positive lower interval limit as the descriptive reference for hybrid versus full.

**2. Sample and exclusions.** [Conversations Gone Awry, Wikipedia](https://convokit.cornell.edu/documentation/awry.html), Zhang et al. (2018). Use the two opening turns and the original fixed pair labels. 1,714 reciprocal pairs and 4,566 opening speaker keys across five pair folds. The 445 pairs with no opening speaker in any other pair cover 1,509 keys. All released groups clear the contributor minimum.

**3. Calibration.** Flat gain zero. The known-answer comparison recovered 83.12% of planted labels. Reversing pair order and changing held features preserved the required training controls. Fixed-residual shift errors were below 1e-8. Each interval uses 2,000 fixed-forecast whole-pair draws.

**4. Result.** **Description.** The estimated hybrid gain was -0.003841 nats [-0.011220, +0.003446]. A one-unit standardized RAGE perturbation changed mean predicted probability by +0.005863 with the residual fixed and -0.021153 after recomputing it.

| Panel | Model | Loss | Gain over full | 95% interval |
| --- | --- | --- | --- | --- |
| All | plain | 0.687446 | +0.052331 | [+0.025402, +0.079280] |
| All | scores | 0.687584 | +0.052193 | [+0.027819, +0.077428] |
| All | hybrid | 0.743617 | -0.003841 | [-0.011220, +0.003446] |
| All | rank38 | 0.675311 | +0.064466 | [+0.041423, +0.088034] |
| All | full | 0.739777 | +0.000000 | [+0.000000, +0.000000] |
| Isolated | plain | 0.688404 | +0.038192 | [-0.011267, +0.088095] |
| Isolated | scores | 0.680414 | +0.046182 | [-0.000248, +0.095615] |
| Isolated | hybrid | 0.733483 | -0.006887 | [-0.020844, +0.007259] |
| Isolated | rank38 | 0.668125 | +0.058471 | [+0.016444, +0.101864] |
| Isolated | full | 0.726596 | +0.000000 | [+0.000000, +0.000000] |

**5. Competing explanations.** Plain cues, 38 frozen scores, rank-38 projection, full representation and orthogonal hybrid. Hold pairs together and retain the original group-isolation sensitivity. Repeated people can widen uncertainty beyond pair intervals.

**6. Engine decision.** Retain the observation as a separate within-forum comparison. The original cross-source decision stands.

**7. Scope.** The isolated subset checks recurrence. The perturbations describe fitted model behavior. They cannot establish a cause of personal attacks or transfer to other communities.

[TP258-ext-wiki38.json](../../../docs/exchange/r45/dec23a/results/TP258-ext-wiki38.json) · [REGISTRATION.md](../../../docs/exchange/r45/dec23a/REGISTRATION.md) · [GPT_PREFLIGHT_REVIEW.md](../../../docs/exchange/r45/dec23a/GPT_PREFLIGHT_REVIEW.md) · [WIKI38_PLAN.md](../../../docs/exchange/r45/dec23a/WIKI38_PLAN.md) · [r45_tp258_ext_wiki38.py](../../../scripts/r45_tp258_ext_wiki38.py) · [r45_tp258_ext_dices.py](../../../scripts/r45_tp258_ext_dices.py) · [r45_awry_transfer.py](../../../scripts/r45_awry_transfer.py) · [r45_wiki_probe.py](../../../scripts/r45_wiki_probe.py) · [r45_tp258_in_domain.py](../../../scripts/r45_tp258_in_domain.py) · [r45_tp258_ext_speakers.py](../../../scripts/r45_tp258_ext_speakers.py) · [r45_tp266_multipref_dices.py](../../../scripts/r45_tp266_multipref_dices.py) · [Report builder](../../../scripts/r48_reports.py)
