# R48-TP281-twolayer · Does the orthogonal layer recover the original survey deficit?

**1. Question and registration.** Does the orthogonal layer recover the original survey deficit? Require at least 75% recovery with no loss on paired escalation.

**2. Sample and exclusions.** Anthropic sycophancy survey and a separate workstation comparison. 30,051 items in 132 groups. Workstation quantities are filed privately.

**3. Calibration.** Both reference arms match every prior item credit. Report paired differences by 2,000 whole-group draws.

**4. Result.** **Offline requirement missed.** The orthogonal model recovers 56.13% of the accuracy gap. It also misses the independent workstation preservation requirement.

| Arm | Accuracy | Gain over Glass38 | Lower | Upper |
| --- | --- | --- | --- | --- |
| Glass38 | 0.580447 | 0 | 0 | 0 |
| dense384 | 0.643107 | 0.06266 | 0.025971 | 0.105567 |
| orthogonal | 0.61562 | 0.035174 | 0.012254 | 0.05658 |
| stanceCosine | 0.593957 | 0.01351 | 0.001898 | 0.026099 |
| semanticGate | 0.59775 | 0.017304 | -0.004659 | 0.041188 |

**5. Competing explanations.** A richer representation can recover topic-specific distinctions. Signed cosine measures similarity only and cannot establish entailment.

**6. Engine decision.** The required offline condition fails. Retain the separately registered arena and the fixed family.

**7. Scope.** This questionnaire tests agreement with the answer key. It does not measure real conflict resolution.

[TP281-twolayer.json](../../../docs/exchange/r48/dec29a/results/TP281-twolayer.json) · [REGISTRATION.md](../../../docs/exchange/r48/dec29a/REGISTRATION.md) · [GPT_PREFLIGHT_REVIEW.md](../../../docs/exchange/r48/dec29a/GPT_PREFLIGHT_REVIEW.md) · [Report builder](../../../scripts/r48_reports.py)
