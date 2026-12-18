# R42-TP204-handoff-form · Do the option scores improve naming beyond the other controls?

**1. Question and prediction.** Do the option scores improve naming beyond the other controls? Descriptive comparison. No new threshold.

**2. Source and size.** Class P. ISEAR and the TP197-name controls. 4,330 training candidates among 7,666 ISEAR reports. 7.54 seconds.

**3. Registered quantities.**

| Half | N | Gain | 2.5% | 97.5% | Band low | Band high | Above band | Operator |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 0 | 1563 | 0.00852179 | 0.003032322 | 0.01408897 | -0.0006159593 | 0.01729492 | False | void |
| 1 | 1582 | 0.02751004 | 0.01820793 | 0.03643092 | -0.0004487493 | 0.01873664 | True | void |

**4. Verdict.** **description.** Both qualified-operator decisions were void. No joint pass is available. Margin 0.010119.

**5. Limit.** A report followed the feeling. The tick cannot establish the options available at the time. Train on one half of respondents and score the other both ways. Use a ridge multinomial head with penalty 1, a common intercept per tick and the original vectors. Hold 17 need scores, intensity indicators and pleasantness in naming. Compare 200 joint rotations. Use five respondent folds, 500 resamples and 50 shuffles for naming.

**6. Withholding and release.** Individual records, texts, identities and fitted personal weights stay with the source. All available group statistics are reportable under DC.

**7. Tables and code.** [TP204-handoff-form.json](../../../docs/exchange/r42/block-129/results/TP204-handoff-form.json) · [TOMPATHY_0.3_ENGINE_PACKET_2026-12-18.md](../../../TOMPATHY_0.3_ENGINE_PACKET_2026-12-18.md) · [w39_week42_r45_option.py](../../../scripts/w39_week42_r45_option.py) · [R42-TP197-name.md](../../../docs/exchange/r48/R42-TP197-name.md) · [Report builder](../../../scripts/r48_reports.py)
