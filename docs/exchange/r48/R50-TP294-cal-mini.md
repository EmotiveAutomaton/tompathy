# R50-TP294-cal-mini · Do the smaller writer’s explicit stops fire reliably?

**1. Question and registration.** Do the smaller writer’s explicit stops fire reliably? Examine generated tokens only.

**2. Sample and exclusions.** Qwen2.5 1.5B Instruct, private GPU-only smoke traces. 200 synthetic prompts in 25 batches of eight.

**3. Calibration.** Require strictly fewer than four missing stops and no blank at 1,024 new tokens.

**4. Result.** **Calibration passed.** 0 completions lacked a stop and 0 were blank.

| Calls | Missing EOS | Blank | Generated tokens |
| --- | --- | --- | --- |
| 200 | 0 | 0 | 54949 |

**5. Competing explanations.** A stop check cannot distinguish a good reply from a short one.

**6. Engine decision.** Apply this check only to adapter training. The larger writer keeps its own decision.

**7. Scope.** No preference adapter was trained by this pilot.

[TP294-cal-mini.json](../../../docs/exchange/r50/jan01a/results/TP294-cal-mini.json) · [STAGE0.md](../../../docs/exchange/r50/jan01a/STAGE0.md) · [GPT_PREFLIGHT_REVIEW.md](../../../docs/exchange/r50/jan01a/GPT_PREFLIGHT_REVIEW.md) · [Report builder](../../../scripts/r48_reports.py)
