# R42-TP204-gate · Can the within-feeling reader predict coping ticks on held respondents?

**1. Question and prediction.** Can the within-feeling reader predict coping ticks on held respondents? Descriptive comparison. No new threshold.

**2. Source and size.** Class P. ISEAR and the TP197-name controls. 4,330 training candidates among 7,666 ISEAR reports. 1.00 seconds.

**3. Registered quantities.**

| Half | N | Log gain | Band low | Band high | Above band |
| --- | --- | --- | --- | --- | --- |
| 0 | 2182 | -0.004124259 | -0.151429 | -0.04086478 | True |
| 1 | 2148 | -0.002192029 | -0.1768946 | -0.06320806 | True |

**4. Verdict.** **description.** The formal rotation-band gate passed in both halves. Both log gains were negative. The head did worse than the feeling-only baseline, so these data do not support predictive improvement.

**5. Limit.** A report followed the feeling. The tick cannot establish the options available at the time. Check mean log score against feeling-only training shares. Require gain above the upper rotation band on each held half. The intercepts enter tick predictions only.

**6. Withholding and release.** Individual records, texts, identities and fitted personal weights stay with the source. All available group statistics are reportable under DC.

**7. Tables and code.** [TP204-gate.json](../../../docs/exchange/r42/block-129/results/TP204-gate.json) · [TOMPATHY_0.3_ENGINE_PACKET_2026-12-18.md](../../../TOMPATHY_0.3_ENGINE_PACKET_2026-12-18.md) · [w39_week42_r45_option.py](../../../scripts/w39_week42_r45_option.py) · [R42-TP197-name.md](../../../docs/exchange/r48/R42-TP197-name.md) · [Report builder](../../../scripts/r48_reports.py)
