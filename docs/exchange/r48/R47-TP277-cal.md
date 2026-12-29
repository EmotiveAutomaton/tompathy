# R47-TP277-cal · Can the revised speech test recover a small planted effect?

**1. Question and registration.** Can the revised speech test recover a small planted effect? The test was expected to detect at least 190 of 200 injected effects.

**2. Sample and exclusions.** Constructed panels with the previous heavy-tailed generator. Each panel has 300 speakers and eight samples per speaker. 200 training speakers and 100 separate test speakers in each panel. No exclusions.

**3. Calibration.** At least 185 detections at a quarter standard deviation. Each null permits eight calls, with 14 allowed in total.

**4. Result.** **Missed.** The test detected 173 of 200 effects (86.5%), 12 below the requirement. Both false-call checks passed.

| Check | Calls | Required |
| --- | --- | --- |
| Injected effect | 173/200 | At least 185 |
| Pitch and gain | 1/200 | At most 8 |
| Continuum, either control | 2/200 | At most 8 |
| Nulls combined | 3/400 | At most 14 |

**5. Competing explanations.** The preceding test detected 136 of 200 in its own control bank. Different draws preclude a paired improvement claim. One false call came from the smooth control and one from the continuous geometry check.

**6. Engine decision.** Keep supervised speech prediction, live display and the expanded calibration closed. Continue unlabelled geometry and the limited timing description.

**7. Scope.** The simulation contains numerical blocks and a conditioning space. It cannot establish that real transformer layers separate words from tone.

[TP277-cal.json](../../../docs/exchange/r47/dec28a/results/TP277-cal.json) · [REGISTRATION.md](../../../docs/exchange/r47/dec28a/REGISTRATION.md) · [GPT_PREFLIGHT_REVIEW.md](../../../docs/exchange/r47/dec28a/GPT_PREFLIGHT_REVIEW.md) · [Report builder](../../../scripts/r48_reports.py)
