# R47-TP278-transport · Does preserving unrelated features also preserve the direction of a prediction?

**1. Question and registration.** Does preserving unrelated features also preserve the direction of a prediction? Moving only the requested coordinate should preserve the orthogonal remainder and reach 95% sign agreement.

**2. Sample and exclusions.** Wikipedia talk-page pairs from Conversations Gone Awry, ConvoKit. Seven saved final-layer encoders and training-only linear approximations of 38 named readings. 1,714 matched pairs. Each row has 190 coordinate comparisons across five folds and five anger comparisons. The same pairs enter all seven encoders.

**3. Calibration.** Numerical change below 1e-12 and empirical agreement of at least 95%. The transfer test is separate.

**4. Result.** **Description.** Agreement rose from 957/1330 to 995/1330 (74.8%). Anger changed from 15/35 to 15/35. Maximum perpendicular change was 7.11e-15.

| Encoder | Clamp | Transport | Anger clamp | Anger transport | Median readout R² | Max change |
| --- | --- | --- | --- | --- | --- | --- |
| achievement | 145 | 151 | 4 | 4 | -0.568 | 7.1e-15 |
| affiliation | 138 | 146 | 2 | 1 | -0.523 | 3.6e-15 |
| base | 141 | 137 | 2 | 1 | -0.106 | 1.1e-15 |
| minilm | 131 | 139 | 1 | 2 | 0.478 | 2.7e-15 |
| power | 127 | 134 | 3 | 2 | -0.535 | 3.6e-15 |
| qwen | 136 | 144 | 2 | 3 | -0.309 | 7.1e-15 |
| smol | 139 | 144 | 1 | 2 | -0.106 | 7.1e-15 |

**5. Competing explanations.** A clamp moves the named reading while holding the original representation fixed. Transport moves the representation too, leaving its perpendicular part in place. All 35 fitted maps had rank 38.

**6. Engine decision.** The numerical check passed. Empirical sign stability fell short. The conditional interval was 67.2% to 77.6% from 2,000 paired linearized resamples.

**7. Scope.** The approximation holds the readout and scaling fixed. Correlated coordinates, imperfect reconstruction and a new outcome fit can still change slopes. The estimate cannot establish causal steering or cross-domain success.

[TP278-transport.json](../../../docs/exchange/r47/dec28a/results/TP278-transport.json) · [REGISTRATION.md](../../../docs/exchange/r47/dec28a/REGISTRATION.md) · [GPT_PREFLIGHT_REVIEW.md](../../../docs/exchange/r47/dec28a/GPT_PREFLIGHT_REVIEW.md) · [Report builder](../../../scripts/r48_reports.py)
