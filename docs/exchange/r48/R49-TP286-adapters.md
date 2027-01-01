# R49-TP286-adapters · Do preference updates improve the small model?

**1. Question and registration.** Do preference updates improve the small model? Compare low-rank preference updates on the same starting model.

**2. Sample and exclusions.** Verified TP286-test receipt. The run date and duration refer to the parent check. Two hundred readiness prompts preceded any preference training.

**3. Calibration.** Fewer than 2% may lack a stop token. Eighteen replies lacked one.

**4. Result.** **Withheld.** Missing stops affected 9% of replies even though all replies contained content.

| Check | Finding |
| --- | --- |
| Missing stop | 18/200 |
| Empty | 0/200 |
| Adapter comparisons | Unavailable |

**5. Competing explanations.** Training could reward brevity independently of the target preference.

**6. Engine decision.** Withhold the adapter comparison and retain the original weights.

**7. Scope.** Dependency decision only. This row adds no observations or independent effect estimate.

[TP286-adapters.json](../../../docs/exchange/r49/dec30a/results/TP286-adapters.json) · [REGISTRATION.md](../../../docs/exchange/r49/dec30a/REGISTRATION.md) · [GPT_PREFLIGHT_REVIEW.md](../../../docs/exchange/r49/dec30a/GPT_PREFLIGHT_REVIEW.md) · [Report builder](../../../scripts/r48_reports.py)
