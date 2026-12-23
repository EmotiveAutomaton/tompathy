# R44-TP249-smorgasbord · How well do the prototype forecasts predict held lexical features?

**1. Question and registration.** How well do the prototype forecasts predict held lexical features? Registered descriptive forecast. The 24/24 panel is primary. The 24/58 panel reuses its test cases.

**2. Sample and exclusions.** AMI (Carletta et al., 2005) and ICSI (Janin et al., 2003), CC BY 4.0. Local pinned CPU MiniLM and ten channel heads. 68,867 distinct turn strings. AMI supplies 24 development meetings, including rank selection. ICSI supplies a fixed 24-meeting holdout and the full 58-meeting sensitivity. Nonoverlapping 72-step windows. 2,000 whole-meeting resamples.

**3. Calibration.** Each method made 0/100 false calls on each rival and missed all strongest planted panels. A predictive description is permitted by the null gates only.

**4. Result.** **Description.** The table measures predictive loss differences in nats per step. No method recovered known states reliably. No rank earns a structural interpretation.

| Stream and meetings | Method | Selected rank | Gain over drift | Lower | Upper | Gain over cloud |
| --- | --- | --- | --- | --- | --- | --- |
| 30 s · 24 | potts | 16 | -1.938678 | -2.371433 | -1.60181 | 0.0261195 |
| 30 s · 24 | prefix | 8 | -1.936067 | -2.374332 | -1.602585 | 0.02873079 |
| 30 s · 24 | seqNMF | 16 | -1.926954 | -2.360333 | -1.593124 | 0.03784393 |
| 30 s · 24 | switchAR | 6 | -1.969353 | -2.469869 | -1.588738 | -0.004555825 |
| 30 s · 24 | transport | 16 | -1.937052 | -2.359776 | -1.610066 | 0.02774572 |
| 30 s · 58 | potts | 16 | -1.771685 | -1.983253 | -1.590054 | 0.03264744 |
| 30 s · 58 | prefix | 8 | -1.76877 | -1.98271 | -1.581812 | 0.03556234 |
| 30 s · 58 | seqNMF | 16 | -1.764955 | -1.977414 | -1.581171 | 0.03937708 |
| 30 s · 58 | switchAR | 6 | -1.767018 | -2.016554 | -1.555053 | 0.03731393 |
| 30 s · 58 | transport | 16 | -1.769361 | -1.975543 | -1.593699 | 0.03497073 |
| Turns · 24 | potts | 8 | -4.689133 | -5.219013 | -4.320246 | 0.06412812 |
| Turns · 24 | prefix | 16 | -4.647907 | -5.143194 | -4.296385 | 0.1053534 |
| Turns · 24 | seqNMF | 16 | -4.627435 | -5.163397 | -4.249357 | 0.1258261 |
| Turns · 24 | switchAR | 16 | -4.656969 | -5.177138 | -4.285788 | 0.0962917 |
| Turns · 24 | transport | 10 | -4.702286 | -5.23782 | -4.331386 | 0.05097474 |
| Turns · 58 | potts | 8 | -4.748142 | -5.100538 | -4.448952 | 0.0599878 |
| Turns · 58 | prefix | 16 | -4.719651 | -5.065214 | -4.425121 | 0.08847855 |
| Turns · 58 | seqNMF | 16 | -4.692958 | -5.047909 | -4.389939 | 0.1151722 |
| Turns · 58 | switchAR | 16 | -4.728753 | -5.086683 | -4.421292 | 0.07937641 |
| Turns · 58 | transport | 10 | -4.758972 | -5.111277 | -4.458297 | 0.0491578 |

**5. Competing explanations.** Sort turns by completion. Thirty-second bins aggregate completed turns and carry the last value across empty bins. All ICSI meetings are held away from tuning because their speakers connect. Intervals resample meetings and cannot establish transfer to independent speaker communities. The rapid Talk subset lacks release support for a trajectory test.

**6. Engine decision.** No discrete-state layer is justified by these comparisons.

**7. Scope.** Lexical features omit tone and a weak detector cannot demonstrate absence.

[TP249-smorgasbord.json](../../../docs/exchange/r44/dec22a/results/TP249-smorgasbord.json) · [REGISTRATION.md](../../../docs/exchange/r44/dec22a/REGISTRATION.md) · [Report builder](../../../scripts/r48_reports.py)
