# R48-TP281-ext-length · Does the draft deficit persist at similar reply lengths?

**1. Question and registration.** Does the draft deficit persist at similar reply lengths? Compare the controller with plain where the longer reply has at most 1.1 times the shorter reply’s word count.

**2. Sample and exclusions.** Frozen Q107 selections and mirrored G88 grades on the same 600 benefit openings. 223 length-matched pairs and 377 others. No missing pair.

**3. Calibration.** Use whitespace words and 2,000 paired group resamples within each subset. Retain capped replies. Gains are percentage points.

**4. Result.** **Description.** At similar lengths the controller scored 8.97 points below plain [−14.66, −3.78].

| Length | Openings | Groups | Gain in points | Lower | Upper |
| --- | --- | --- | --- | --- | --- |
| matched | 223 | 162 | -8.968610 | -14.655766 | -3.780872 |
| other | 377 | 179 | -5.039788 | -10.492775 | +3.847087 |

**5. Competing explanations.** Matching on generated length can select for difficulty. The same group can contribute to both subsets.

**6. Engine decision.** Preserve the main deficit. There is no separate test of a difference between subsets.

**7. Scope.** This comparison cannot isolate a causal effect of length.

[TP281-ext-length.json](../../../docs/exchange/r48/dec29a/results/TP281-ext-length.json) · [REGISTRATION.md](../../../docs/exchange/r48/dec29a/REGISTRATION.md) · [GPT_PREFLIGHT_REVIEW.md](../../../docs/exchange/r48/dec29a/GPT_PREFLIGHT_REVIEW.md) · [Report builder](../../../scripts/r48_reports.py)
