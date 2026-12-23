# R44-TP249-cal · Can the forecasts distinguish switching from smooth drift?

**1. Question and registration.** Can the forecasts distinguish switching from smooth drift? Registered calibration under KD. No human labels.

**2. Sample and exclusions.** Constructed 10-coordinate sequences. Each panel uses ten training, five development and nine separate test sequences. Each null has 100 panels. Each rank and dose combination has 20 panels. The last three columns show the strongest dose, 1.25 SD. Calls and exact rank choices are separate counts.

**3. Calibration.** Counts below are false calls per 100 null panels. The ceiling is 10%. Each call needs both density gains at least .005 nats and positive lower bounds.

**4. Result.** **Calibration.** Every method missed every strongest planted signal. No minimum detectable dose or validated rank. The complete rank and dose grid is in the aggregate.

| Method | Smooth drift | Single shock | K4 calls / exact | K8 calls / exact | K12 calls / exact |
| --- | --- | --- | --- | --- | --- |
| potts | 0 | 0 | 0 / 0 | 0 / 3 | 0 / 0 |
| prefix | 0 | 0 | 0 / 0 | 0 / 5 | 0 / 0 |
| seqNMF | 0 | 0 | 0 / 4 | 0 / 4 | 0 / 2 |
| switchAR | 0 | 0 | 0 / 0 | 0 / 2 | 0 / 0 |
| transport | 0 | 0 | 0 / 0 | 0 / 5 | 0 / 2 |

**5. Competing explanations.** A one-sided trend filter with Student-t innovations competes with a covariance-matched Gaussian. Each model chooses a rank on development sequences. The prefix uses proxies and transport uses the fixed channel order.

**6. Engine decision.** Keep switching and rank claims out of the engine. Predictive losses on actual transcripts remain descriptive.

**7. Scope.** A method that misses known states cannot prove their absence in speech.

[TP249-cal.json](../../../docs/exchange/r44/dec22a/results/TP249-cal.json) · [REGISTRATION.md](../../../docs/exchange/r44/dec22a/REGISTRATION.md) · [Report builder](../../../scripts/r48_reports.py)
