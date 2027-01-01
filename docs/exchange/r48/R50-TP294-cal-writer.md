# R50-TP294-cal-writer · Does every writer route have enough space?

**1. Question and registration.** Does every writer route have enough space? Use one allowance across the comparison.

**2. Sample and exclusions.** Qwen3.5 9B, seven routes on Spark. 30 distinct excluded prompts per route.

**3. Calibration.** Require less than 3% caps in each route and no blanks. Step all routes to 1,536 if any route exceeds 3%.

**4. Result.** **Calibration passed.** The final allowance was 1,024 tokens across all seven routes.

| Budget | Route | Calls | Caps | Blanks | Tokens |
| --- | --- | --- | --- | --- | --- |
| 1024 | estimated | 30 | 0 | 0 | 5448 |
| 1024 | experiment | 30 | 0 | 0 | 7792 |
| 1024 | one | 30 | 0 | 0 | 5917 |
| 1024 | partner | 30 | 0 | 0 | 5647 |
| 1024 | plain | 30 | 0 | 0 | 8106 |
| 1024 | speaker | 30 | 0 | 0 | 5027 |
| 1024 | zero | 30 | 0 | 0 | 5294 |

**5. Competing explanations.** Longer responses can themselves affect preference. Preserve the length comparison.

**6. Engine decision.** Keep the 1.5B stop check separate.

**7. Scope.** Excluded examples do not establish success on the main prompts.

[TP294-cal-writer.json](../../../docs/exchange/r50/jan01a/results/TP294-cal-writer.json) · [STAGE0.md](../../../docs/exchange/r50/jan01a/STAGE0.md) · [GPT_PREFLIGHT_REVIEW.md](../../../docs/exchange/r50/jan01a/GPT_PREFLIGHT_REVIEW.md) · [Report builder](../../../scripts/r48_reports.py)
