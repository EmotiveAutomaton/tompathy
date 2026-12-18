# R42-TP204-cal · How much separation does the option test recover with constructed ticks?

**1. Question and prediction.** How much separation does the option test recover with constructed ticks? Descriptive comparison. No new threshold.

**2. Source and size.** Class P. ISEAR and the TP197-name controls. 4,330 training candidates among 7,666 ISEAR reports. 679.70 seconds.

**3. Registered quantities.**

| World | Trials | Gate in both | Inside head met | Plain above both bands |
| --- | --- | --- | --- | --- |
| random | 20 | 3 | 0 | unavailable |
| feeling | 20 | 4 | 0 | 3 |
| 0.0 | 20 | 20 | 0 | unavailable |
| 0.25 | 20 | 20 | 0 | unavailable |
| 0.5 | 20 | 20 | 1 | unavailable |
| 1.0 | 20 | 20 | 5 | unavailable |

**4. Verdict.** **calibration.** The margin was 0.010119. The .00, .25, .50 and 1.00 planted separations yielded 0, 0, 1, 5 recoveries in 20 trials each. Recovery rose, but no planted separation reached 16 of 20. Even at 1.0 only five recovered.

**5. Limit.** A report followed the feeling. The tick cannot establish the options available at the time. Train on one half of respondents and score the other both ways. Use a ridge multinomial head with penalty 1, feeling-specific tick intercepts and the original vectors. Hold 17 need scores, intensity indicators and pleasantness in naming. Compare 200 joint rotations. Use five respondent folds, 500 resamples and 50 shuffles for naming. Use the largest null 95th percentile across halves, random ticks, within-feeling shuffles and the zero displacement condition. The first two cells use permutations, and the last four use a hidden direction for synthetic ticks.

**6. Withholding and release.** Individual records, texts, identities and fitted personal weights stay with the source. All available group statistics are reportable under DC.

**7. Tables and code.** [TP204-cal.json](../../../docs/exchange/r42/block-129/results/TP204-cal.json) · [TOMPATHY_0.3_ENGINE_PACKET_2026-12-18.md](../../../TOMPATHY_0.3_ENGINE_PACKET_2026-12-18.md) · [w39_week42_r45_option.py](../../../scripts/w39_week42_r45_option.py) · [R42-TP197-name.md](../../../docs/exchange/r48/R42-TP197-name.md) · [Report builder](../../../scripts/r48_reports.py)
