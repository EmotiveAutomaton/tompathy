# R50-TP293-test · Do partner forecasts and text transfer jointly support the speech model?

**1. Question and registration.** Do partner forecasts and text transfer jointly support the speech model? Adding speech should improve the worst timing comparison by .008. Both trajectory sizes must transfer to text, with matched p at most .005.

**2. Sample and exclusions.** Verified timing, text and causal comparisons on the same training-selected trajectories. 4,982 eligible forecast prefixes, 12,444 aligned transcripts and 200 matched schedules.

**3. Calibration.** Require both comparison families. Take the largest one-sided group p and retain all five Holm positions. Positive lower bounds are required.

**4. Result.** **Missed.** Partner forecasts failed. The 13-direction matched KL comparison also missed. The raw joint p is .974513.

| Required comparison | Minimum lower bound | Largest raw p |
| --- | --- | --- |
| Voice addition | -0.021519 | 0.974513 |
| Text transfer | 0.000040 | 0.036982 |

**5. Competing explanations.** Worst partner gain was −.009836. The largest matched transfer p was .014925. Timing passed separately.

**6. Engine decision.** Withhold speech projections and live use. Keep the original family size and wait for its remaining results before adjustment.

**7. Scope.** These tests concern anonymous continuous trajectories on the eligible recordings. They cannot establish a discrete emotion inventory.

[TP293-test.json](../../../docs/exchange/r50/jan01a/results/TP293-test.json) · [REGISTRATION.md](../../../docs/exchange/r50/jan01a/REGISTRATION.md) · [SPEECH_SELECTION.md](../../../docs/exchange/r50/jan01a/SPEECH_SELECTION.md) · [STAGE0_QUALIFICATION.md](../../../docs/exchange/r50/jan01a/STAGE0_QUALIFICATION.md) · [TP293_ESTIMAND.md](../../../docs/exchange/r50/jan01a/TP293_ESTIMAND.md) · [DUAL_CLOCK.md](../../../docs/exchange/r50/jan01a/DUAL_CLOCK.md) · [PARTNER_SCORE.md](../../../docs/exchange/r50/jan01a/PARTNER_SCORE.md) · [STREAM_TRANSFER.md](../../../docs/exchange/r50/jan01a/STREAM_TRANSFER.md) · [Report builder](../../../scripts/r48_reports.py)
