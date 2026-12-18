# R42-TP206-fits · How closely do the fitted models reproduce the coping counts?

**1. Question and prediction.** How closely do the fitted models reproduce the coping counts? Descriptive comparison. No new threshold.

**2. Source and size.** Class P. ISEAR coping table, TP185-coping-table. Warriner, Kuperman and Brysbaert (2013) norms. Goodman (1979). Six rows without joy, five codes. 0.007 seconds.

**3. Registered quantities.**

| Model | df | Deviance | Reference below of 300 | 2.5% | 97.5% | Fear + anger residual share | Distance ratio |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 0 | 20 | 541.7601 | unavailable | unavailable | unavailable | unavailable | unavailable |
| b1 | 12 | 226.2426 | unavailable | unavailable | unavailable | unavailable | unavailable |
| b2 | 6 | 71.61285 | unavailable | unavailable | unavailable | unavailable | 0.7843077 |
| c | 12 | 300.6833 | unavailable | unavailable | unavailable | 0.4005325 | unavailable |
| c3 | 8 | 230.4135 | unavailable | unavailable | unavailable | 0.3556979 | unavailable |

**4. Verdict.** **description.** The two free dimensions had the lowest deviance, 71.613. The earlier one-line fit gave 80.69206 (TP197-line, cited without refitting). Row scores for b2 in fear, anger, sadness, disgust, shame, guilt order are (+0.269, +0.131), (-0.395, +1.596), (-1.915, -0.233), (+0.129, -1.714), (+0.812, -0.359), (+1.173, +0.562).

**5. Limit.** The table was already seen. Independent row draws omit shared respondents. Single words stand in for feelings. Answers followed the event. Conditional multinomial likelihood profiles row totals. Models 0, b1, b2, c and c3 use independence, one or two free axes, and two or three fixed norms. Weighted orthonormal b2 row axes. References use 300 refitted multinomial tables per model when shown.

**6. Withholding and release.** Individual records, texts, identities and fitted personal weights stay with the source. All available group statistics are reportable under DC.

**7. Tables and code.** [TP206-fits.json](../../../docs/exchange/r42/block-123/results/TP206-fits.json) · [TOMPATHY_0.3_ENGINE_PACKET_2026-12-18.md](../../../TOMPATHY_0.3_ENGINE_PACKET_2026-12-18.md) · [counts45C-plan.json](../../../docs/exchange/r42/block-123/counts45C-plan.json) · [w39_week42_cpu16.py](../../../scripts/w39_week42_cpu16.py) · [w39_week42_r45_b.py](../../../scripts/w39_week42_r45_b.py) · [R42-TP197-line.md](../../../docs/exchange/r48/R42-TP197-line.md) · [Report builder](../../../scripts/r48_reports.py)
