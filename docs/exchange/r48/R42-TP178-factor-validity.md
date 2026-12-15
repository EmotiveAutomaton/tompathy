# R42-TP178-factor-validity · Were correction factors defined in every original worry bootstrap draw?

**1. Question and prediction.** Were correction factors defined in every original worry bootstrap draw? Recompute each reliability correction on the original 2,000 writer draws.

**2. Source and size.** Class P. Worry Waves, 1,152 writers with all three waves. 2,304 transitions across two intervals.

**3. Registered quantities.**

| Arm | Point factor | Draws | Undefined | Finite minimum | Finite maximum |
| --- | --- | --- | --- | --- | --- |
| current-score | 1.650662 | 2000 | 1 | 1.547993 | 1.771074 |
| current-score-exact | 1.000024 | 2000 | 0 | 1 | 1.000725 |
| primary-current | 1.054063 | 2000 | 0 | 1.050968 | 1.05485 |
| primary-later | 1.053727 | 2000 | 0 | 1.044835 | 1.054841 |
| wave-1-to-2-current | 1.054039 | 2000 | 0 | 1.048373 | 1.05449 |
| wave-1-to-2-later | 1.05392 | 2000 | 0 | 1.038704 | 1.054575 |
| wave-2-to-3-current | 1.054052 | 2000 | 0 | 1.04263 | 1.0557 |
| wave-2-to-3-later | 1.053395 | 2000 | 0 | 1.029386 | 1.055667 |

**4. Verdict.** **numerical check.** One of 2,000 draws had an undefined factor in the arm adjusted for a noisy current score.

**5. Limit.** Withhold that corrected interval. All primary current and later factors were finite. The original prediction of a larger later lead still misses. The lag margin was .097484. A separately registered correction model would be needed for a replacement interval.

**6. Withholding and release.** Individual records, texts, identities and fitted personal weights stay with the source. All available group statistics are reportable under DC.

**7. Tables and code.** [TP178-factor-validity.json](../../../docs/exchange/r42/block-54/results/TP178-factor-validity.json) · [w39_week42_worry_factor_registration.json](../../../scripts/w39_week42_worry_factor_registration.json) · [Report builder](../../../scripts/r48_reports.py)
