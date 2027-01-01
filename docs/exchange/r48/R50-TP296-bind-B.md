# R50-TP296-bind-B · Can Cheng use four independent scenario folds in each study?

**1. Question and registration.** Can Cheng use four independent scenario folds in each study? Hold out one scenario at a time.

**2. Sample and exclusions.** Spark projected scenario numbers and checked Winning Arguments and AnnoMI source signatures. Study 2 has 804 rows and Study 3 has 800. AnnoMI has 133 session keys.

**3. Calibration.** Require four complete strata per study. Participant overlap must be checked again before fitting.

**4. Result.** **Description.** Each study has four groups. Wording does not merge the scenarios.

| Study | 1 | 2 | 3 | 4 |
| --- | --- | --- | --- | --- |
| S2 | 205 | 197 | 206 | 196 |
| S3 | 205 | 198 | 199 | 198 |

**5. Competing explanations.** Repeated language could still carry information across prompts. Report that overlap separately.

**6. Engine decision.** Use the four fixed strata and a conditional participant bootstrap.

**7. Scope.** Four scenarios do not support broad scenario inference.

[TP296-bind-B.json](../../../docs/exchange/r50/jan01a/results/TP296-bind-B.json) · [STAGE0.md](../../../docs/exchange/r50/jan01a/STAGE0.md) · [GPT_PREFLIGHT_REVIEW.md](../../../docs/exchange/r50/jan01a/GPT_PREFLIGHT_REVIEW.md) · [Report builder](../../../scripts/r48_reports.py)
