# R49-TP287-swap-cal · How often does an unrelated voice appear to improve partner timing predictions?

**1. Question and registration.** How often does an unrelated voice appear to improve partner timing predictions? At most ten of 200 swaps may show a positive lower confidence limit.

**2. Sample and exclusions.** Seamless first-person sides from 27 connected components. Match unrelated voices within each fold by duration. 17,689 transcript segments. Exclude 745 censored segments before counting overlaps and timing losses. Retain 12,444 segments, including 55 with one fewer interval after the [1 ms resampling margin](../r49/dec30a/CLOCK.md).

**3. Calibration.** After full verification of 23,197 arrays use 2,000 paired whole-component draws per swap and count a positive 2.5th percentile as a false call.

**4. Result.** **Passed.** Within the limit with 0/200 false calls. The median of within-swap median absolute duration mismatches was 0.4920 seconds.

| Timing check | Segments |
| --- | --- |
| Censored | 745 |
| Already speaking | 3455 |
| Too short | 1042 |
| Outside audio | 0 |
| Lost the only interval to the margin | 3 |
| Used | 12444 |

**5. Competing explanations.** Duration or component structure can produce apparent gains in the absence of any genuine speaker signal.

**6. Engine decision.** Permit the time-safe partner subset for the offline audit.

**7. Scope.** The endpoint is partner onset within one second. Pitch, emotion, actual voice benefit and live performance remain untested.

[TP287-swap-cal.json](../../../docs/exchange/r49/dec30a/results/TP287-swap-cal.json) · [REGISTRATION.md](../../../docs/exchange/r49/dec30a/REGISTRATION.md) · [GPT_PREFLIGHT_REVIEW.md](../../../docs/exchange/r49/dec30a/GPT_PREFLIGHT_REVIEW.md) · [Report builder](../../../scripts/r48_reports.py)
