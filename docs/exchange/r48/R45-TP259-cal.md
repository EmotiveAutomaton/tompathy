# R45-TP259-cal · Does voice add identifiable information after speaker normalization?

**1. Question and registration.** Does voice add identifiable information after speaker normalization? Speaker centering should remove the planted nuisance effects.

**2. Sample and exclusions.** Synthetic cues and simulated transcript features. No demographic fields. 660 observations, 132 simulated speakers, 27 groups and five folds per panel. 2,000 whole-group draws per contrast.

**3. Calibration.** At most five calls per null. Require monotonic recovery and at least 160 at .25 SD with gain of .005 nats and lower bound above zero.

**4. Result.** **Could not say.** At .25 SD the instrument recovered 157 of 200 effects. It needed 160.

| Check | Detected | Panels |
| --- | --- | --- |
| Transcript only | 0 | 100 |
| Pause confound | 0 | 100 |
| .10 SD | 1 | 200 |
| .25 SD | 157 | 200 |
| .40 SD | 200 | 200 |

**5. Competing explanations.** The simulated octave, microphone gain and pause-frequency confounds produced zero calls. The paired plant changes both cues and assent interactions.

**6. Engine decision.** Hold TP259-masked-1p. Retain the original decision.

**7. Scope.** The miss measures the power of this feature simulation. It cannot rule out a vocal signal in speech.

[TP259-cal.json](../../../docs/exchange/r45/dec23a/results/TP259-cal.json) · [REGISTRATION.md](../../../docs/exchange/r45/dec23a/REGISTRATION.md) · [GPT_PREFLIGHT_REVIEW.md](../../../docs/exchange/r45/dec23a/GPT_PREFLIGHT_REVIEW.md) · [Report builder](../../../scripts/r48_reports.py)
