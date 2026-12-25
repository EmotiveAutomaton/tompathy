# R45-TP258-ext-menu-confidence · Did overconfidence explain the loss on four-answer menus?

**1. Question and registration.** Did overconfidence explain the loss on four-answer menus? The earlier loss gap prompted a test of confidence using a fixed transformation, with no tuning on the held answers.

**2. Sample and exclusions.** [Community Alignment](https://huggingface.co/datasets/facebook/community-alignment-dataset), Meta and the Community Alignment authors, CC BY 4.0. Reused the fixed held predictions from [the menu study](R45-TP258-ext-menus.md). The transformation divides both models’ log odds by four. 350 four-answer menus, two raters per menu, 700 distinct raters. No rater, normalized prompt or answer recurred across selected menus. All estimates clear the 11-person floor. Five menu folds supplied the saved forecasts. No new texts, exclusions or model calls.

**3. Calibration.** One flat, one planted and one reversed case gave .50, 1 and 0 accuracy. Complement parity, cross entropy within 1e-12 and sign invariance passed. Intervals use 2,000 paired whole-menu draws with forecasts fixed. The captured receipt matched the original loss gap. Confidence, accuracy and loss identities passed locally. The interval limits come from the runner and lack a second independent calculation.

**4. Result.** **Description.** The augmented model averaged 74.0% confidence and 54.9% accuracy. Quartering both models’ log odds reduced its deficit from 0.20582 to 0.01309 nats. The remaining interval included zero. The transformation preserved every decision.

| Predictor | Quantity | Estimate | Low | High |
| --- | --- | --- | --- | --- |
| Length and punctuation | Accuracy | 0.5914286 | 0.5371429 | 0.6400714 |
| Length and punctuation | Mean confidence | 0.58818 | 0.5787595 | 0.5975724 |
| Length and punctuation | Confidence less accuracy | -0.003248548 | -0.05396026 | 0.04956687 |
| Length and punctuation | Accuracy gain over simple | 0 | 0 | 0 |
| Length and punctuation | Original gain over simple (nats) | 0 | 0 | 0 |
| Length and punctuation | Gain from quartering (nats) | -0.0008709292 | -0.0214567 | 0.0214979 |
| Length and punctuation | Gain over simple after quartering both (nats) | 0 | 0 | 0 |
| Length and punctuation | Gain over 50% after quartering (nats) | 0.01002446 | 0.002428633 | 0.01733959 |
| With 38 scores | Accuracy | 0.5485714 | 0.4942857 | 0.6000714 |
| With 38 scores | Mean confidence | 0.7398509 | 0.7253004 | 0.75378 |
| With 38 scores | Confidence less accuracy | 0.1912794 | 0.1366076 | 0.2448784 |
| With 38 scores | Accuracy gain over simple | -0.04285714 | -0.1057143 | 0.02 |
| With 38 scores | Original gain over simple (nats) | -0.2058237 | -0.3335679 | -0.1030205 |
| With 38 scores | Gain from quartering (nats) | 0.1918625 | 0.1098684 | 0.2935609 |
| With 38 scores | Gain over simple after quartering both (nats) | -0.01309028 | -0.04202812 | 0.01033311 |
| With 38 scores | Gain over 50% after quartering (nats) | -0.003065811 | -0.03276961 | 0.02156753 |

**5. Competing explanations.** The two models predicted whether two raters chose different answers. The original difference in choice accuracy was imprecise. Flat 50% confidence provides a separate loss reference.

**6. Engine decision.** The fixed confidence change removed most of the observed loss gap. No reliable advantage emerged for adding the scores. Keep the original result and all five primary decisions.

**7. Scope.** This exploratory reuse of a single panel cannot establish an optimal temperature or generalization to another collection.

[TP258-ext-menu-confidence.json](../../../docs/exchange/r45/dec23a/results/TP258-ext-menu-confidence.json) · [REGISTRATION.md](../../../docs/exchange/r45/dec23a/REGISTRATION.md) · [GPT_PREFLIGHT_REVIEW.md](../../../docs/exchange/r45/dec23a/GPT_PREFLIGHT_REVIEW.md) · [CONFIDENCE_PLAN.md](../../../docs/exchange/r45/dec23a/CONFIDENCE_PLAN.md) · [r45_fixed_confidence.py](../../../scripts/r45_fixed_confidence.py) · [r45_tp258_ext_menu_confidence.py](../../../scripts/r45_tp258_ext_menu_confidence.py) · [Report builder](../../../scripts/r48_reports.py)
