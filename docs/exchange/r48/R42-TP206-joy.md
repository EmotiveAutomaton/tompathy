# R42-TP206-joy · How closely do the fitted models reproduce the coping counts?

**1. Question and prediction.** How closely do the fitted models reproduce the coping counts? Descriptive comparison. No new threshold.

**2. Source and size.** Class P. ISEAR coping table, TP185-coping-table. Warriner, Kuperman and Brysbaert (2013) norms. Goodman (1979). Seven rows with joy, five codes. 1.904 seconds.

**3. Registered quantities.**

| Model | df | Deviance | Reference below of 300 | 2.5% | 97.5% | Fear + anger residual share | Distance ratio |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 0 | 24 | 1489.256 | 300 | 12.41548 | 36.53185 | unavailable | unavailable |
| b1 | 15 | 428.6919 | 300 | 5.481324 | 27.8055 | unavailable | unavailable |
| b2 | 8 | 135.1932 | 300 | 2.438357 | 15.61048 | unavailable | 0.3695478 |
| c | 16 | 398.0913 | 300 | 7.034126 | 30.40051 | 0.4171758 | unavailable |
| c3 | 12 | 310.9999 | 300 | 4.430509 | 25.33134 | 0.3176517 | unavailable |

**4. Verdict.** **description.** The two free dimensions had the lowest deviance, 135.193. Every observed deviance exceeded all 300 draws from its own model. Row scores for b2 in fear, anger, sadness, disgust, shame, guilt, joy order are (+0.951, +0.363), (+0.260, +0.545), (-0.299, +2.024), (-0.007, -0.562), (+0.584, -0.829), (+0.764, -1.015), (-2.243, -0.610).

**5. Limit.** The table was already seen. Independent row draws omit shared respondents. Single words stand in for feelings. Answers followed the event. Conditional multinomial likelihood profiles row totals. Models 0, b1, b2, c and c3 use independence, one or two free axes, and two or three fixed norms. Weighted orthonormal b2 row axes. References use 300 refitted multinomial tables per model when shown.

**6. Withholding and release.** Individual records, texts, identities and fitted personal weights stay with the source. All available group statistics are reportable under DC.

**7. Tables and code.** [TP206-joy.json](../../../docs/exchange/r42/block-123/results/TP206-joy.json) · [TOMPATHY_0.3_ENGINE_PACKET_2026-12-18.md](../../../TOMPATHY_0.3_ENGINE_PACKET_2026-12-18.md) · [counts45C-plan.json](../../../docs/exchange/r42/block-123/counts45C-plan.json) · [w39_week42_cpu16.py](../../../scripts/w39_week42_cpu16.py) · [w39_week42_r45_b.py](../../../scripts/w39_week42_r45_b.py) · [R42-TP197-line.md](../../../docs/exchange/r48/R42-TP197-line.md) · [Report builder](../../../scripts/r48_reports.py)
