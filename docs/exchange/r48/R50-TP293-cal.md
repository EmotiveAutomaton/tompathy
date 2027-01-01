# R50-TP293-cal · Can a model identify a planted benefit from a partner’s voice?

**1. Question and registration.** Can a model identify a planted benefit from a partner’s voice? Estimate held-out gains per turn against words alone and words with a different speaker.

**2. Sample and exclusions.** Made signals use the original timing roster’s group and fold numbers only. Of 12,444 segments in 27 groups, 4,982 closed-prefix examples in 26 groups supply the layout. Five test folds contain 241, 2,212, 2,169, 202 and 158 turns.

**3. Calibration.** Allow eight false gains and require 188 recoveries per 200. Each fit chooses S2 or S3 without held outcomes. Both paired lower bounds must exceed zero on 2,000 whole-component resamples.

**4. Result.** **Per-turn calibration passed.** The per-turn control passed. The original equal-component sensitivity missed power. The correction reproduced every original fold selection, leakage reading and interval before changing the denominator.

| Average over | False gains | Recoveries | Decision |
| --- | --- | --- | --- |
| Components | 0 | 173 | Miss |
| Turns | 0 | 200 | Pass |

**5. Competing explanations.** Seven contributing groups had fewer than 11 turns. Giving every group the same weight emphasizes sparse groups. S2 won all 1,000 selections. The largest squared word correlation was .04722 rounded upward.

**6. Engine decision.** Carry both summaries forward. Use the packet’s gain per turn, with each sampled group contributing all of its turns. The hypotheses concern different populations.

**7. Scope.** Both calculations used the same synthetic evidence. No participant outcome entered this test. Leakage in real speech still requires a training-only check.

[TP293-cal.json](../../../docs/exchange/r50/jan01a/results/TP293-cal.json) · [STAGE0.md](../../../docs/exchange/r50/jan01a/STAGE0.md) · [GPT_PREFLIGHT_REVIEW.md](../../../docs/exchange/r50/jan01a/GPT_PREFLIGHT_REVIEW.md) · [TP293_ESTIMAND.md](../../../docs/exchange/r50/jan01a/TP293_ESTIMAND.md) · [Report builder](../../../scripts/r48_reports.py)
