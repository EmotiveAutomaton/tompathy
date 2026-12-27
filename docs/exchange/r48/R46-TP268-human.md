# R46-TP268-human · Does reply wording predict outcomes beyond length and prompt?

**1. Question and registration.** Does reply wording predict outcomes beyond length and prompt? The reply embedding should lower prediction error on groups excluded from fitting.

**2. Sample and exclusions.** Community Alignment choice proportions, PRISM first-turn scores and Cheng et al. (2026), Studies 2 and 3. Keep repair and trust separate in each study. Community holds out connected prompts and menus, PRISM holds out connected authors and prompts, and Cheng holds out repeated prompt text. Study 3 uses the first assistant answer following a user submission.

**3. Calibration.** Squared error uses the training outcome variance for each held fold. Each group has equal weight and 2,000 draws resample whole groups. These are descriptive intervals.

**4. Result.** **Description.** The reply embedding reduced held-out error with an interval above zero for 2 of 4 measured outcomes.

| Source | Outcome | Rows | Groups | Baseline error | Full error | Error reduction [95% interval] |
| --- | --- | --- | --- | --- | --- | --- |
| S2 | Held | — | — | — | — | insufficient independent prompt groups |
| S3 | repair | 800 | 792 | 0.94563 | 0.94142 | +0.00421 [-0.02855, +0.03539] |
| S3 | trust | 797 | 790 | 1.00361 | 1.00332 | +0.00029 [-0.00796, +0.00802] |
| community | voteShare | 11712 | 2759 | 0.92334 | 0.69741 | +0.22594 [+0.20690, +0.24399] |
| prism | score | 29563 | 1200 | 0.90560 | 0.83987 | +0.06573 [+0.05756, +0.07367] |

**5. Competing explanations.** The baseline receives the prompt embedding and both word counts. The full model also receives the reply embedding. Penalties are chosen separately in training-only folds.

**6. Engine decision.** Keep the natural-response tests distinct from any later scoring of generated replies. A weak instrument cannot establish a policy advantage.

**7. Scope.** Repeated judges and templates can affect agreement. Survey outcomes after a conversation need not reflect the first reply alone. Held rows lack sufficient independent support.

[TP268-human.json](../../../docs/exchange/r46/dec26a/results/TP268-human.json) · [REGISTRATION.md](../../../docs/exchange/r46/dec26a/REGISTRATION.md) · [GPT_PREFLIGHT_REVIEW.md](../../../docs/exchange/r46/dec26a/GPT_PREFLIGHT_REVIEW.md) · [Report builder](../../../scripts/r48_reports.py)
