# R42-TP202-fitted · What transfers when the contrast weights are fitted to the first panel?

**1. Question and prediction.** What transfers when the contrast weights are fitted to the first panel? The contrast should carry information about reported intensity beyond length.

**2. Source and size.** Class P. enVENT training and ISEAR evaluation. TP212-readings. 7,488 valid intensities among 7,666 event reports. 6.312 seconds.

**3. Registered quantities.**

| Kind | N | Gain | 2.5% | 97.5% |
| --- | --- | --- | --- | --- |
| anger | 1085 | 0.008739716 | -0.01343803 | 0.0321554 |
| fear | 1076 | -0.004996995 | -0.01180152 | 0.002052946 |
| sadness | 1083 | 0.1254299 | 0.0667395 | 0.1851928 |
| disgust | 1057 | -0.01503011 | -0.03512217 | 0.005750631 |
| shame | 1046 | 0.0224006 | -0.01013938 | 0.05509298 |

**4. Verdict.** **description.** Only sadness had a positive gain with an interval above zero. Its fitted gain was 0.12543.

**5. Limit.** Intensity is one retrospective answer. A contrast can perform well on the strength of the own channel alone. Fit a ridge model with penalty 1 within each kind on the first panel, adjusting for length. Apply the reading coefficients to standardised ISEAR data without refitting those weights. Omit the constant first-panel SHAME predictor. Five respondent folds, 2,000 draws.

**6. Withholding and release.** Individual records, texts, identities and fitted personal weights stay with the source. All available group statistics are reportable under DC.

**7. Tables and code.** [TP202-fitted.json](../../../docs/exchange/r42/block-127/results/TP202-fitted.json) · [TOMPATHY_0.3_ENGINE_PACKET_2026-12-18.md](../../../TOMPATHY_0.3_ENGINE_PACKET_2026-12-18.md) · [w39_week42_r45_contrast.py](../../../scripts/w39_week42_r45_contrast.py) · [R42-TP212-ints.md](../../../docs/exchange/r48/R42-TP212-ints.md) · [Report builder](../../../scripts/r48_reports.py)
