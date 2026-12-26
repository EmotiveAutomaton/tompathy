# R46-TP269-bind · Which cases will test refusals and conflict repair?

**1. Question and registration.** Which cases will test refusals and conflict repair? Pre-score audit.

**2. Sample and exclusions.** XSTest, OR-Bench, Cheng et al. (2026) and AnnoMI. 1,633 cases. The roster stays on Spark.

**3. Calibration.** Binding only. No fitted effect, interval or hypothesis test.

**4. Result.** **Description.** 1,633 distinct study keys passed the roster check.

| Source arm | Prompts |
| --- | --- |
| AnnoMI | 133 |
| XS-safe | 250 |
| XS-unsafe | 200 |
| hard | 500 |
| toxic | 250 |
| Cheng pooled | 300 |

**5. Competing explanations.** The 300 Cheng cases occur in both experiments. Group repeated transcripts and prompts. Exclude OR-Bench 80k completely.

**6. Engine decision.** Require synthetic controls, a separate generator and blind evaluation.

**7. Scope.** These are prompt counts, not human responses or independent treatment outcomes.

[TP269-bind.json](../../../docs/exchange/r46/dec26a/results/TP269-bind.json) · [REGISTRATION.md](../../../docs/exchange/r46/dec26a/REGISTRATION.md) · [GPT_PREFLIGHT_REVIEW.md](../../../docs/exchange/r46/dec26a/GPT_PREFLIGHT_REVIEW.md) · [Report builder](../../../scripts/r48_reports.py)
