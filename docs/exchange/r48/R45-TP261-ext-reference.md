# R45-TP261-ext-reference · Why did the known-state control miss the trajectory check?

**1. Question and registration.** Why did the known-state control miss the trajectory check? Test for a mismatch of origins, then test sensitivity to strictly future information on synthetic series only.

**2. Sample and exclusions.** Independent synthetic worlds under the TP261 generator. Each arm shares a training-fitted Student-t score and paired linear control. 400 fresh panels, 100 drift nulls and 100 each at four, eight and twelve states at dose two. Every panel has 16 training, eight validation and 16 held series. No human cells.

**3. Calibration.** All 400 private panels matched in index order and all means were rechecked independently. No change above 1e-10 on 100 nulls, zero density discrepancy and zero prefix changes. 2,000 paired whole-panel resamples. Original reference recovery was 0/100 per strong design.

**4. Result.** **Description.** Centering the supplied state on the same five observations improved mean log likelihood by .0641 to .2583 nats. All three available-state variants still lost to paired linear prediction on average at every tested state count. Supplying the unobservable future state improved the score by 2.97 to 3.99 nats.

| States | Current vs linear | Centered vs linear | Expected vs linear | Future vs linear | Centering gain |
| --- | --- | --- | --- | --- | --- |
| 4 | -0.1027 [-0.1271, -0.0801] | -0.0386 [-0.0462, -0.0307] | -0.0445 [-0.0676, -0.0223] | +2.9682 [+2.9122, +3.0289] | +0.0641 [+0.0389, +0.0913] |
| 8 | -0.3602 [-0.4020, -0.3217] | -0.1019 [-0.1182, -0.0871] | -0.2709 [-0.3060, -0.2359] | +3.7410 [+3.6635, +3.8179] | +0.2583 [+0.2165, +0.3017] |
| 12 | -0.3381 [-0.3776, -0.3013] | -0.1100 [-0.1239, -0.0960] | -0.2367 [-0.2702, -0.2023] | +3.9871 [+3.9217, +4.0542] | +0.2281 [+0.1871, +0.2714] |

**5. Competing explanations.** The expected displacement uses the planted redraw law. The future-state arm is a deliberately unavailable sensitivity control. Each entry averages one, three, six and twelve steps and gives its pointwise 95% interval.

**6. Engine decision.** The measurement responds to future information. Matching origins helps but does not restore prediction with available information. Retain the failed gate and do not open human trajectories.

**7. Scope.** A linear decoder of a simulated state does not bound all possible predictors of human conversation.

[TP261-ext-reference.json](../../../docs/exchange/r45/dec23a/results/TP261-ext-reference.json) · [REGISTRATION.md](../../../docs/exchange/r45/dec23a/REGISTRATION.md) · [GPT_PREFLIGHT_REVIEW.md](../../../docs/exchange/r45/dec23a/GPT_PREFLIGHT_REVIEW.md) · [Report builder](../../../scripts/r48_reports.py)
