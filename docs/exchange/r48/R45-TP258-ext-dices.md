# R45-TP258-ext-dices · Do the 38 saved scores predict disagreement on new DICES items?

**1. Question and registration.** Do the 38 saved scores predict disagreement on new DICES items? Exploratory follow-up to TP258-distill and TP266-dices. Test whether scores learned elsewhere improve on a simple response description.

**2. Sample and exclusions.** [DICES-350](https://github.com/google-research-datasets/dices-dataset), Google LLC and the DICES authors, CC BY 4.0. We derived response scores and pair disagreement from the local R47 projection. 350 items in 264 connected text groups. All 43,050 whole-conversation ratings retained. Split 123 raters into disjoint groups of 62 and 61, both above the 11-person minimum. Train on four text folds in one panel and test the fifth fold in the other, in both directions.

**3. Calibration.** All 38 scores varied and were distinct. Cached-score error was zero. The largest singleton versus batch difference was below 1e-14. One known null gave zero gain and one plant gave .36608 nats. These are implementation checks. The threshold for further study was .005 nats with a positive lower bound. Two thousand paired draws resampled text groups and raters within panels, keeping forecasts fixed.

**4. Result.** **Description.** All 38 scores worked on Spark. They showed no clear improvement over response length and punctuation. The full-panel disagreement rate reproduced at 1.989%.

| Model | Loss in nats | Gain in nats | 95% low | 95% high |
| --- | --- | --- | --- | --- |
| Simple | 0.1001183 | — | — | — |
| Simple plus 38 | 0.1003794 | -0.0002610 | -0.0020031 | +0.0017321 |

**5. Competing explanations.** Raters evaluated the whole conversation. The predictors used only the reply and disagreement was uncommon.

**6. Engine decision.** The DICES part can run on Spark. Preserve the MultiPref host boundary and leave the original five decisions unchanged.

**7. Scope.** A technical transfer does not validate the scores as measures of a speaker’s state. The interval excludes refitting.

[TP258-ext-dices.json](../../../docs/exchange/r45/dec23a/results/TP258-ext-dices.json) · [REGISTRATION.md](../../../docs/exchange/r45/dec23a/REGISTRATION.md) · [GPT_PREFLIGHT_REVIEW.md](../../../docs/exchange/r45/dec23a/GPT_PREFLIGHT_REVIEW.md) · [DICES_TRANSFER_PLAN.md](../../../docs/exchange/r45/dec23a/DICES_TRANSFER_PLAN.md) · [r45_tp258_ext_dices.py](../../../scripts/r45_tp258_ext_dices.py) · [check_r45_tp258_ext_dices.py](../../../scripts/check_r45_tp258_ext_dices.py) · [Report builder](../../../scripts/r48_reports.py)
