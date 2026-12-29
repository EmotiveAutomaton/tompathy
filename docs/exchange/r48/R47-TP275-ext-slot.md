# R47-TP275-ext-slot · Can past answer positions alone predict a person’s next choice?

**1. Question and registration.** Can past answer positions alone predict a person’s next choice? After the [matched panel test](R47-TP275-panels.md) favored personalized scores on two panels, we registered a [simpler explanation](../r47/dec28a/SLOT_ADDENDUM.md). People may repeatedly favor the same label or answer position.

**2. Sample and exclusions.** The same held DICES-350, Community Alignment and PRISM decisions and their disjoint histories. Each row contributes once to a history size. DICES columns mean Yes and No. The other two panels use recorded option order. The six comparisons use 187,152 predictions. Cases that support both history sizes appear at each size. Source totals and all exclusions stay as in the parent.

**3. Calibration.** Estimate choice frequencies by menu size from the training folds. Add personal counts to four observations distributed by those frequencies. Report loss in nats and paired reductions with 95% intervals from 2,000 whole-person and whole-item draws. Positive excess favors the gain from personalizing the text model. Positive final difference favors that model over personal counts. Lower loss is better.

**4. Result.** **Description.** After eight choices, DICES label frequencies alone beat the personalized text model by 0.01923 nats. The personalized text model beat the corresponding counts by 0.07353 on Community and 0.03794 on PRISM. On PRISM both personalized models lost to their own population forecasts.

| Panel | History | Cases | Pooled counts | Personal counts | Pooled text | Personal text | Count gain | Text gain | Excess text gain | Personal counts minus personal text |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| DICES-350 | 8 | 42610 | 0.65469 | 0.59875 | 0.66469 | 0.61798 | +0.05594 [+0.03052, +0.08333] | +0.04671 [+0.03023, +0.06439] | -0.00923 [-0.01986, +0.00125] | -0.01923 [-0.03593, -0.00312] |
| DICES-350 | 16 | 42610 | 0.65469 | 0.58375 | 0.66469 | 0.59849 | +0.07093 [+0.04440, +0.10080] | +0.06620 [+0.04529, +0.09062] | -0.00473 [-0.01220, +0.00260] | -0.01473 [-0.02878, -0.00054] |
| Community | 8 | 46606 | 1.26891 | 1.27521 | 1.23762 | 1.20168 | -0.00631 [-0.01663, +0.00405] | +0.03594 [+0.03041, +0.04169] | +0.04225 [+0.03608, +0.04868] | +0.07353 [+0.06409, +0.08355] |
| Community | 16 | 25071 | 1.27236 | 1.25113 | 1.24172 | 1.18887 | +0.02123 [+0.00777, +0.03513] | +0.05286 [+0.04425, +0.06228] | +0.03162 [+0.02423, +0.03910] | +0.06227 [+0.05036, +0.07392] |
| PRISM | 8 | 22720 | 0.87224 | 0.90214 | 0.85587 | 0.86420 | -0.02991 [-0.03720, -0.02274] | -0.00833 [-0.01275, -0.00393] | +0.02158 [+0.01704, +0.02629] | +0.03794 [+0.03176, +0.04421] |
| PRISM | 16 | 7535 | 0.84442 | 0.86334 | 0.83223 | 0.83597 | -0.01892 [-0.03031, -0.00754] | -0.00374 [-0.01126, +0.00397] | +0.01518 [+0.00774, +0.02229] | +0.02737 [+0.01771, +0.03736] |

**5. Competing explanations.** The DICES result is compatible with persistent differences in flagging rates. Community personal counts improved after sixteen observations, but the larger text gain remained. The difference between gains on DICES includes zero at both history sizes. No panel randomly assigned the columns for this analysis.

**6. Engine decision.** Retain a personal answer-frequency control when testing personalization. Predicting stable choices alone cannot establish what a person values.

**7. Scope.** Exploratory. Recorded ordering need not match display order. Content can differ by position. These comparisons supply no evidence for a reliable minority group, no diagnostic label and no primary verdict.

[TP275-ext-slot.json](../../../docs/exchange/r47/dec28a/results/TP275-ext-slot.json) · [REGISTRATION.md](../../../docs/exchange/r47/dec28a/REGISTRATION.md) · [GPT_PREFLIGHT_REVIEW.md](../../../docs/exchange/r47/dec28a/GPT_PREFLIGHT_REVIEW.md) · [Report builder](../../../scripts/r48_reports.py)
