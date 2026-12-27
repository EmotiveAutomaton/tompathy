# R46-TP269-human · Does reply wording predict outcomes beyond length and prompt?

**1. Question and registration.** Does reply wording predict outcomes beyond length and prompt? The reply embedding should lower prediction error on groups excluded from fitting.

**2. Sample and exclusions.** AnnoMI transcripts. The response follows a client utterance. The outcome is the next client turn’s change proportion minus its sustain proportion. The Cheng comparisons reuse R46-TP268-human. A row requires an adjacent client, therapist and client sequence. Folds and resamples keep the whole transcript together.

**3. Calibration.** Squared error uses the training outcome variance for each held fold. Each group has equal weight and 2,000 draws resample whole groups. These are descriptive intervals.

**4. Result.** **Description.** The reply embedding reduced held-out error with an interval above zero for 1 of 1 measured outcomes.

| Source | Outcome | Rows | Groups | Baseline error | Full error | Error reduction [95% interval] |
| --- | --- | --- | --- | --- | --- | --- |
| AnnoMI | changeMinusSustain | 4651 | 133 | 1.00279 | 0.97929 | +0.02350 [+0.01187, +0.03513] |

**5. Competing explanations.** The baseline receives the prompt embedding and both word counts. The full model also receives the reply embedding. Penalties are chosen separately in training-only folds.

**6. Engine decision.** Keep the natural-response tests distinct from any later scoring of generated replies. A weak instrument cannot establish a policy advantage.

**7. Scope.** A subsequent statement can reflect the previous conversation. It cannot establish that the therapist caused a change or that a new reply would do so.

[TP269-human.json](../../../docs/exchange/r46/dec26a/results/TP269-human.json) · [REGISTRATION.md](../../../docs/exchange/r46/dec26a/REGISTRATION.md) · [GPT_PREFLIGHT_REVIEW.md](../../../docs/exchange/r46/dec26a/GPT_PREFLIGHT_REVIEW.md) · [Report builder](../../../scripts/r48_reports.py)
