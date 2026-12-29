# R47-TP276-deep · Does the conversation control result persist over 800 additional panels?

**1. Question and registration.** Does the conversation control result persist over 800 additional panels? The planted contrast should remain detectable and false positives should remain uncommon.

**2. Sample and exclusions.** The original generator, operators and first 200 panels with 800 additional indices. 1,000 synthetic panels per condition. Prefix and appended receipts verified separately.

**3. Calibration.** Preserve the first calibration decision. These counts describe operating characteristics over more draws.

**4. Result.** **Description.** Detected 993 of 1,000 planted interactions. Neither control gave a false call.

| Comparison | First 200 | Next 800 | All 1,000 |
| --- | --- | --- | --- |
| solo | 0 | 0 | 0 |
| yoked | 0 | 0 | 0 |
| planted | 197 | 796 | 993 |

**5. Competing explanations.** The extra draws reduce simulation uncertainty under this particular generator.

**6. Engine decision.** Keep the original calibration and every observational requirement in force.

**7. Scope.** The original 200 panels are included in the total. This is no independent replication on human data.

[TP276-deep.json](../../../docs/exchange/r47/dec28a/results/TP276-deep.json) · [REGISTRATION.md](../../../docs/exchange/r47/dec28a/REGISTRATION.md) · [GPT_PREFLIGHT_REVIEW.md](../../../docs/exchange/r47/dec28a/GPT_PREFLIGHT_REVIEW.md) · [Report builder](../../../scripts/r48_reports.py)
