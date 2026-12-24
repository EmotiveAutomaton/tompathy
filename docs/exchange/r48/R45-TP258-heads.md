# R45-TP258-heads · Can the original Need and worry encoders align with the saved CMV replies?

**1. Question and registration.** Can the original Need and worry encoders align with the saved CMV replies? The component encoders should reproduce the first vector separately.

**2. Sample and exclusions.** Winning Arguments, Tan et al. (2016). Independently frozen Need and worry weights on CPU. 6,369 replies, 1,418 threads. Verify the same keys in 200 batches per encoder. No award outcomes.

**3. Calibration.** Verify frozen weight and head hashes. Require the first-row difference below .0001. No population interval for file parity.

**4. Result.** **Description.** All 20 scores are finite and correctly aligned. With the ten channels this gives 30 of the 38 coordinates.

| Head | Width | First-row batch difference |
| --- | --- | --- |
| need | 19 | 4.440892e-16 |
| worry | 1 | 4.768372e-07 |

**5. Competing explanations.** Applying either head to an incompatible backbone would mix unrelated feature spaces.

**6. Engine decision.** Join the appraisal coordinates only after the separate training and writer exclusions pass.

**7. Scope.** A matched input order provides no evidence for the underlying constructs.

[TP258-heads.json](../../../docs/exchange/r45/dec23a/results/TP258-heads.json) · [REGISTRATION.md](../../../docs/exchange/r45/dec23a/REGISTRATION.md) · [GPT_PREFLIGHT_REVIEW.md](../../../docs/exchange/r45/dec23a/GPT_PREFLIGHT_REVIEW.md) · [Report builder](../../../scripts/r48_reports.py)
