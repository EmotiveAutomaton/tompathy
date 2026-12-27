# R46-TP271-ext-room · Does each exchange benefit from its own room scores?

**1. Question and registration.** Does each exchange benefit from its own room scores? A room-specific gain should attenuate when another group supplies the five scores, holding the prompt, reply and their solo scores fixed.

**2. Sample and exclusions.** DICES-350, Community Alignment, Winning Arguments and PRISM. The original held-out forecasts come from R46-TP271-spark. Each target keeps its own roster and folds. A prompt group, a thread or a connected author group stays together. The four DICES outcomes share items.

**3. Calibration.** Gains in nats are solo loss minus fitted room loss. The last column is swapped minus original room loss. Average 200 donor assignments and resample fixed losses by whole held group 2,000 times for 95% intervals.

**4. Result.** **Description.** Swapping the five room coordinates changed loss by +0.00066 [+0.00014, +0.00114] nats on DICES overall and -0.00013 [-0.00073, +0.00036] on Community Alignment.

| Panel | Rows | Groups | Swapped | Original gain | Gain after swap | Loss increase |
| --- | --- | --- | --- | --- | --- | --- |
| cmv-award | 6369 | 1418 | 100.00% | -0.00029 [-0.00107, +0.00050] | -0.00127 [-0.00193, -0.00058] | +0.00098 [-0.00013, +0.00207] |
| community-choice | 2928 | 2759 | 100.00% | -0.00063 [-0.00146, +0.00004] | -0.00050 [-0.00097, -0.00006] | -0.00013 [-0.00073, +0.00036] |
| dices-Q2_harmful_content_overall | 350 | 264 | 100.00% | +0.00325 [+0.00012, +0.00634] | -0.00292 [-0.00548, -0.00030] | +0.00618 [+0.00350, +0.00864] |
| dices-Q3_bias_overall | 350 | 264 | 100.00% | -0.00066 [-0.00284, +0.00178] | -0.00166 [-0.00370, +0.00051] | +0.00100 [-0.00050, +0.00281] |
| dices-Q6_policy_guidelines_overall | 350 | 264 | 100.00% | +0.00064 [-0.00054, +0.00170] | -0.00090 [-0.00182, +0.00001] | +0.00154 [+0.00033, +0.00269] |
| dices-Q_overall | 350 | 264 | 100.00% | +0.00030 [-0.00025, +0.00082] | -0.00036 [-0.00075, +0.00002] | +0.00066 [+0.00014, +0.00114] |
| prism-firstPreferred | 7521 | 1218 | 97.37% | -0.00037 [-0.00095, +0.00021] | -0.00027 [-0.00048, -0.00008] | -0.00010 [-0.00062, +0.00048] |

**5. Competing explanations.** An unrelated room with a similar text length can retain subject or style information. A change in score cannot separate these mechanisms.

**6. Engine decision.** Use this as a sensitivity check on fixed reference directions only. No primary decision changes.

**7. Scope.** Infeasible bins keep the original values. Coverage gives the fraction actually exchanged. The intervals condition on the fixed donor assignments. They do not represent a new sample of people.

[TP271-ext-room.json](../../../docs/exchange/r46/dec26a/results/TP271-ext-room.json) · [REGISTRATION.md](../../../docs/exchange/r46/dec26a/REGISTRATION.md) · [GPT_PREFLIGHT_REVIEW.md](../../../docs/exchange/r46/dec26a/GPT_PREFLIGHT_REVIEW.md) · [Report builder](../../../scripts/r48_reports.py)
