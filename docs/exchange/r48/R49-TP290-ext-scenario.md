# R49-TP290-ext-scenario · Does grouping by scenario restore the required independent sample?

**1. Question and registration.** Does grouping by scenario restore the required independent sample? Undo the wording bridge and require 50 distinct eligible groups.

**2. Sample and exclusions.** Study 3 of Cheng et al. on Spark, before outcomes. 800 logs, 792 distinct normalized openings and no missing scenario numbers.

**3. Calibration.** Use the identical first user turn in both counts. Remove only the links induced by repeated text.

**4. Result.** **Missed.** The number of groups rose from one to four. All four have at least 198 rows.

| Key | Groups | Largest group |
| --- | --- | --- |
| Scenario with wording links | 1 | 800 |
| Scenario alone | 4 | 205 |

**5. Competing explanations.** The prompt graph erased real boundaries. The supplied scenario number also has very few distinct values.

**6. Engine decision.** The repair improves separation but still misses 50. Retain the hold.

**7. Scope.** Different wordings cannot serve as independent scenarios under this design.

[TP290-ext-scenario.json](../../../docs/exchange/r49/dec30a/results/TP290-ext-scenario.json) · [REGISTRATION.md](../../../docs/exchange/r49/dec30a/REGISTRATION.md) · [GPT_PREFLIGHT_REVIEW.md](../../../docs/exchange/r49/dec30a/GPT_PREFLIGHT_REVIEW.md) · [Report builder](../../../scripts/r48_reports.py)
