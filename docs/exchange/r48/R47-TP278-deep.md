# R47-TP278-deep · Does the transfer control result persist over 800 additional panels?

**1. Question and registration.** Does the transfer control result persist over 800 additional panels? The planted contrast should remain detectable and false positives should remain uncommon.

**2. Sample and exclusions.** The original generator, operators and first 200 panels with 800 additional indices. 1,000 synthetic panels per condition. Prefix and appended receipts verified separately.

**3. Calibration.** Preserve the first calibration decision. These counts describe operating characteristics over more draws.

**4. Result.** **Description.** Detected 1,000 of 1,000 planted shifts. The named model beat the derived axes alone in 21 null panels, never both rivals together.

| Comparison | First 200 | Next 800 | All 1,000 |
| --- | --- | --- | --- |
| jointNull | 0 | 0 | 0 |
| rankNull | 7 | 14 | 21 |
| fullNull | 0 | 0 | 0 |
| planted | 200 | 800 | 1000 |

**5. Competing explanations.** The extra draws reduce simulation uncertainty under this particular generator.

**6. Engine decision.** Keep the original calibration and every observational requirement in force.

**7. Scope.** The original 200 panels are included in the total. This is no independent replication on human data.

[TP278-deep.json](../../../docs/exchange/r47/dec28a/results/TP278-deep.json) · [REGISTRATION.md](../../../docs/exchange/r47/dec28a/REGISTRATION.md) · [GPT_PREFLIGHT_REVIEW.md](../../../docs/exchange/r47/dec28a/GPT_PREFLIGHT_REVIEW.md) · [Report builder](../../../scripts/r48_reports.py)
