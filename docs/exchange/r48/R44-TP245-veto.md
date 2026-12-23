# R44-TP245-veto · Does hesitation help predict an objection after assent?

**1. Question and registration.** Does hesitation help predict an objection after assent? Prespecified next-objection alternative, descriptive.

**2. Sample and exclusions.** Seamless audio and annotations on the workstation. Meta, Seamless Interaction (CC BY-NC 4.0). 17,359 assent openers in 213 sessions, with 776 next objection openers. The next same-speaker segment must start within 120 seconds. Use five speaker-connected folds and 2,000 whole-session draws.

**3. Calibration.** TP245-cal 2/50 lexical and 0/50 pitch false calls, .45 SD minimum. This narrower timing description has no independent admission test.

**4. Result.** **Description.** The timing features worsened held forecasts. Log loss rose from .18553 to .18698.

| Comparison | Estimate | 95% lower | 95% upper |
| --- | --- | --- | --- |
| Gain in nats | -0.001447258 | -0.00250796 | -0.0004766235 |

**5. Competing explanations.** The baseline uses turn size, wording and punctuation. The added features use the partner voice interval, overlap and a delay over .7 s. This is the timing-only branch.

**6. Engine decision.** Do not flag reluctant assent on this basis.

**7. Scope.** An explicit objection opener is a behavioral proxy and does not establish reluctance.

[TP245-veto.json](../../../docs/exchange/r44/dec22a/results/TP245-veto.json) · [REGISTRATION.md](../../../docs/exchange/r44/dec22a/REGISTRATION.md) · [Report builder](../../../scripts/r48_reports.py)
