# R45-TP261-bind · How many speaker components support a test?

**1. Question and registration.** How many speaker components support a test? Pre-score audit.

**2. Sample and exclusions.** AMI and ICSI (Carletta et al., 2005 and Janin et al., 2003). Wikipedia Talk via ConvoKit. Verified historical metadata and cached table digest. No trajectory opened for estimation.

**3. Calibration.** Binding only. No fitted effect, interval or hypothesis test.

**4. Result.** **Description.** AMI has 34 connected components. All 75 ICSI meetings form one component.

| Source | Meetings | Connected components |
| --- | --- | --- |
| ami | 171 | 34 |
| icsi | 75 | 1 |

**5. Competing explanations.** A meeting split in ICSI would mix recurring speakers across folds.

**6. Engine decision.** Use five AMI folds and keep ICSI together. Require the planted gate and three null banks first.

**7. Scope.** Prior rapid gaps do not establish enough five-turn sequences.

[TP261-bind.json](../../../docs/exchange/r45/dec23a/results/TP261-bind.json) · [REGISTRATION.md](../../../docs/exchange/r45/dec23a/REGISTRATION.md) · [GPT_PREFLIGHT_REVIEW.md](../../../docs/exchange/r45/dec23a/GPT_PREFLIGHT_REVIEW.md) · [Report builder](../../../scripts/r48_reports.py)
