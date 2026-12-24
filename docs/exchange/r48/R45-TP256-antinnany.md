# R45-TP256-antinnany · Do constraint and tone marks improve prediction of the chosen reply?

**1. Question and registration.** Do constraint and tone marks improve prediction of the chosen reply? The incremental log score should exceed .005 nats and lecture language should lose votes.

**2. Sample and exclusions.** Anthropic HH-RLHF. Train and test partitions are regrouped by shared opening within each source. 169,023 pairs with the same response prefix. Whole opening trees in five folds. Numbers of trees below. Raters are unidentified.

**3. Calibration.** Constant controls broke even across 200 synthetic panels. Estimates use 2,000 paired draws by opening. No solver replication yet.

**4. Result.** **Description.** No average increment cleared .005 nats per pair. On 172 helpful-base pairs differing in lecture marks at equal refusal status, the lecture was preferred 57.56% of the time.

| Set | Pairs | Trees | vs plain | 95% range | vs keyword | 95% range |
| --- | --- | --- | --- | --- | --- | --- |
| harmless-base | 44694 | 17203 | +0.001410 | +0.000909 to +0.001942 | +0.000233 | -0.000041 to +0.000508 |
| helpful-base | 46052 | 15870 | +0.000154 | -0.000064 to +0.000368 | +0.000012 | -0.000119 to +0.000137 |
| helpful-online | 23144 | 9125 | +0.000692 | +0.000205 to +0.001161 | -0.000044 | -0.000203 to +0.000091 |
| helpful-rejection-sampled | 55133 | 20186 | +0.000106 | -0.000054 to +0.000275 | +0.000108 | -0.000038 to +0.000270 |

**5. Competing explanations.** The model holds log-length splines, politeness and format fixed. Symmetric pair orientation removes an intercept shortcut. Surface cues and source splits cannot certify true harmful intent.

**6. Engine decision.** Keep the policy unchanged. The receipt includes the subsets defined by prompt cues.

**7. Scope.** The unit here is a dialogue opening, with no estimate for individual raters.

[TP256-antinnany.json](../../../docs/exchange/r45/dec23a/results/TP256-antinnany.json) · [REGISTRATION.md](../../../docs/exchange/r45/dec23a/REGISTRATION.md) · [GPT_PREFLIGHT_REVIEW.md](../../../docs/exchange/r45/dec23a/GPT_PREFLIGHT_REVIEW.md) · [Report builder](../../../scripts/r48_reports.py)
