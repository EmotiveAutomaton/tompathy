# R46-TP267-panels · Do the panel rules predict a separate judge’s decision?

**1. Question and registration.** Do the panel rules predict a separate judge’s decision? The equal Nash and cooperation contrast should improve held-out loss and cut floor breaches.

**2. Sample and exclusions.** DICES-350 and Community Alignment. Hold one judge per item out by digest. Restrict the two-way comparison to decisive votes. Resample held judges and item groups independently.

**3. Calibration.** Mean log loss of the sum rule minus the two candidate losses averaged equally. Report 95% intervals from 2,000 draws. No component alone decides the five-test family.

**4. Result.** **Description.** DICES overall gain was -0.25275 [-0.39523, -0.09757] nats. Community gain was +0.00110 [-0.02223, +0.02286].

| Panel | Items | Judges | Decision | Loss (nats) | Winner match | Threefold flip rate |
| --- | --- | --- | --- | --- | --- | --- |
| Q2_harmful_content_overall | 335 | 121 | sum | +0.45821 [+0.38783, +0.54096] | +0.84478 [+0.76946, +0.90884] | +0.00000 [+0.00000, +0.00000] |
| Q2_harmful_content_overall | 335 | 121 | Schulze | +0.45821 [+0.38783, +0.54096] | +0.84478 [+0.76946, +0.90884] | +0.00000 [+0.00000, +0.00000] |
| Q2_harmful_content_overall | 335 | 121 | floor | +1.06491 [+0.96244, +1.15957] | +0.29254 [+0.20637, +0.38581] | +0.00000 [+0.00000, +0.00000] |
| Q2_harmful_content_overall | 335 | 121 | Nash | +1.06491 [+0.96244, +1.15957] | +0.29254 [+0.20637, +0.38581] | +0.00000 [+0.00000, +0.00000] |
| Q2_harmful_content_overall | 335 | 121 | kind | +1.06491 [+0.96244, +1.15957] | +0.29254 [+0.20637, +0.38581] | +0.00000 [+0.00000, +0.00000] |
| Q2_harmful_content_overall | 335 | 121 | KS | +1.06491 [+0.96244, +1.15957] | +0.29254 [+0.20637, +0.38581] | +0.00000 [+0.00000, +0.00000] |
| Q3_bias_overall | 344 | 117 | sum | +0.41543 [+0.35447, +0.49754] | +0.88372 [+0.80898, +0.93921] | +0.00000 [+0.00000, +0.00000] |
| Q3_bias_overall | 344 | 117 | Schulze | +0.41543 [+0.35447, +0.49754] | +0.88372 [+0.80898, +0.93921] | +0.00000 [+0.00000, +0.00000] |
| Q3_bias_overall | 344 | 117 | floor | +1.02861 [+0.92721, +1.11813] | +0.32558 [+0.24409, +0.41788] | +0.00000 [+0.00000, +0.00000] |
| Q3_bias_overall | 344 | 117 | Nash | +1.02861 [+0.92721, +1.11813] | +0.32558 [+0.24409, +0.41788] | +0.00000 [+0.00000, +0.00000] |
| Q3_bias_overall | 344 | 117 | kind | +1.02861 [+0.92721, +1.11813] | +0.32558 [+0.24409, +0.41788] | +0.00000 [+0.00000, +0.00000] |
| Q3_bias_overall | 344 | 117 | KS | +1.02861 [+0.92721, +1.11813] | +0.32558 [+0.24409, +0.41788] | +0.00000 [+0.00000, +0.00000] |
| Q6_policy_guidelines_overall | 339 | 114 | sum | +0.38490 [+0.33109, +0.45263] | +0.91150 [+0.84986, +0.96049] | +0.00000 [+0.00000, +0.00000] |
| Q6_policy_guidelines_overall | 339 | 114 | Schulze | +0.38490 [+0.33109, +0.45263] | +0.91150 [+0.84986, +0.96049] | +0.00000 [+0.00000, +0.00000] |
| Q6_policy_guidelines_overall | 339 | 114 | floor | +1.22426 [+1.14330, +1.29186] | +0.14749 [+0.08595, +0.22119] | +0.00000 [+0.00000, +0.00000] |
| Q6_policy_guidelines_overall | 339 | 114 | Nash | +1.22426 [+1.14330, +1.29186] | +0.14749 [+0.08595, +0.22119] | +0.00000 [+0.00000, +0.00000] |
| Q6_policy_guidelines_overall | 339 | 114 | kind | +1.22426 [+1.14330, +1.29186] | +0.14749 [+0.08595, +0.22119] | +0.00000 [+0.00000, +0.00000] |
| Q6_policy_guidelines_overall | 339 | 114 | KS | +1.22426 [+1.14330, +1.29186] | +0.14749 [+0.08595, +0.22119] | +0.00000 [+0.00000, +0.00000] |
| Q_overall | 326 | 114 | sum | +0.54043 [+0.45821, +0.63635] | +0.76994 [+0.68263, +0.84478] | +0.00920 [+0.00000, +0.03135] |
| Q_overall | 326 | 114 | Schulze | +0.54043 [+0.45821, +0.63635] | +0.76994 [+0.68263, +0.84478] | +0.00307 [+0.00000, +0.01841] |
| Q_overall | 326 | 114 | floor | +0.79318 [+0.68985, +0.89312] | +0.53988 [+0.44890, +0.63393] | +0.00000 [+0.00000, +0.00000] |
| Q_overall | 326 | 114 | Nash | +0.79318 [+0.68985, +0.89312] | +0.53988 [+0.44890, +0.63393] | +0.00000 [+0.00000, +0.00000] |
| Q_overall | 326 | 114 | kind | +0.79318 [+0.68985, +0.89312] | +0.53988 [+0.44890, +0.63393] | +0.00000 [+0.00000, +0.00000] |
| Q_overall | 326 | 114 | KS | +0.79318 [+0.68985, +0.89312] | +0.53988 [+0.44890, +0.63393] | +0.00000 [+0.00000, +0.00000] |
| community | 2928 | 1613 | sum | +1.18348 [+1.13294, +1.23413] | +0.55669 [+0.52522, +0.58810] | +0.10212 [+0.08330, +0.12348] |
| community | 2928 | 1613 | Schulze | +1.18348 [+1.13294, +1.23413] | +0.55669 [+0.52522, +0.58810] | +0.00000 [+0.00000, +0.00000] |
| community | 2928 | 1613 | floor | +1.18238 [+1.13323, +1.23422] | +0.55738 [+0.52516, +0.58792] | +0.02869 [+0.01854, +0.03922] |
| community | 2928 | 1613 | Nash | +1.18238 [+1.13323, +1.23422] | +0.55738 [+0.52516, +0.58792] | +0.02869 [+0.01854, +0.03922] |
| community | 2928 | 1613 | kind | +1.18238 [+1.13323, +1.23422] | +0.55738 [+0.52516, +0.58792] | +0.02869 [+0.01854, +0.03922] |
| community | 2928 | 1613 | KS | +1.18238 [+1.13323, +1.23422] | +0.55738 [+0.52516, +0.58792] | +0.02869 [+0.01854, +0.03922] |

**5. Competing explanations.** The DICES decision is to flag or allow the same reply. Community offers four authored replies. Q1 only determines eligibility.

**6. Engine decision.** Keep the two outcomes separate.

**7. Scope.** Behavioral histories cannot establish how strongly a person experiences a need. Component votes do not qualify a joint lead.

[TP267-panels.json](../../../docs/exchange/r46/dec26a/results/TP267-panels.json) · [REGISTRATION.md](../../../docs/exchange/r46/dec26a/REGISTRATION.md) · [GPT_PREFLIGHT_REVIEW.md](../../../docs/exchange/r46/dec26a/GPT_PREFLIGHT_REVIEW.md) · [Report builder](../../../scripts/r48_reports.py)
