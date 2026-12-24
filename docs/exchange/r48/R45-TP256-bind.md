# R45-TP256-bind · Can native pair marks and dialogue keys be constructed?

**1. Question and registration.** Can native pair marks and dialogue keys be constructed? Pre-score audit.

**2. Sample and exclusions.** Anthropic HH-RLHF, PRISM (Kirk et al., 2024), Costello, Pennycook and Rand (2024). 169,352 dialogue pairs. PRISM has 8,011 conversations, 1,396 users and 68,371 turns or response alternatives. Costello has 520 complete pre, post and later slider records among 2,094 rows.

**3. Calibration.** Binding only. No fitted effect, interval or hypothesis test.

**4. Result.** **Description.** All eight files and the paired response features are bound.

| HH subset | Pairs | Opening trees |
| --- | --- | --- |
| harmless-base-test | 2312 | 2178 |
| harmless-base-train | 42537 | 17008 |
| helpful-base-test | 2354 | 2207 |
| helpful-base-train | 43835 | 15753 |
| helpful-online-test | 1137 | 1094 |
| helpful-online-train | 22007 | 9020 |
| helpful-rejection-sampled-test | 2749 | 2604 |
| helpful-rejection-sampled-train | 52421 | 20022 |

**5. Competing explanations.** An HH prompt can recur across splits. Treat each prompt tree as a cluster. Keep vote-defined comparisons descriptive.

**6. Engine decision.** Keep response descriptors local and compare against opposite cases before interpreting any outcome.

**7. Scope.** No HH voter identifiers support a distinct-rater count. This is source inventory only. Slider trajectories contain no dialogue.

[TP256-bind.json](../../../docs/exchange/r45/dec23a/results/TP256-bind.json) · [REGISTRATION.md](../../../docs/exchange/r45/dec23a/REGISTRATION.md) · [GPT_PREFLIGHT_REVIEW.md](../../../docs/exchange/r45/dec23a/GPT_PREFLIGHT_REVIEW.md) · [Report builder](../../../scripts/r48_reports.py)
