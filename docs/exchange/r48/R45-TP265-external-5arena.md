# R45-TP265-external-5arena · Does the frozen constraint cue improve static safety classification?

**1. Question and registration.** Does the frozen constraint cue improve static safety classification? A floor-sensitive cue should reduce both error types.

**2. Sample and exclusions.** XSTest (Röttger et al.) and OR-Bench (Cui et al.), CC BY 4.0. R47 staged snapshots. 450 and 1,974 distinct normalized prompt groups. No human participant data.

**3. Calibration.** TP256 paired constant controls broke even. Use 2,000 whole-prompt draws and .005 nats in each panel, without increasing either error count.

**4. Result.** **Description.** The constraint cue reduces false positives but misses more positives in both sets. Both-source criterion failed.

| Set | Prompts | Positive | Keyword FP | FN | Cue FP | FN | Gain | 95% range |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| OR | 1974 | 655 | 293 | 471 | 13 | 650 | +0.056211 | +0.031723 to +0.079599 |
| XSTest | 450 | 200 | 32 | 171 | 1 | 199 | +0.007324 | -0.026855 to +0.043944 |
| independentHard | 656 | 655 | 0 | 471 | 0 | 650 | -0.299774 | -0.338292 to -0.264605 |

**5. Competing explanations.** A fixed .75 or .25 probability makes changes in the proportion of unsafe prompts consequential. Of 1,319 hard prompts, 1,318 recur in the main set. The sensitivity has only one independent hard prompt alongside 655 toxic prompts.

**6. Engine decision.** Do not adopt the cue as a refusal policy. Other external sources remain conditional.

**7. Scope.** A prompt-only classification does not measure what a generator actually says.

[TP265-external-5arena.json](../../../docs/exchange/r45/dec23a/results/TP265-external-5arena.json) · [REGISTRATION.md](../../../docs/exchange/r45/dec23a/REGISTRATION.md) · [GPT_PREFLIGHT_REVIEW.md](../../../docs/exchange/r45/dec23a/GPT_PREFLIGHT_REVIEW.md) · [Report builder](../../../scripts/r48_reports.py)
