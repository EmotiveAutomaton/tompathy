# R43-TP241-swap · Can an equal exchange improve an existing agreement without reducing either person’s payoff?

**1. Question and prediction.** Can an equal exchange improve an existing agreement without reducing either person’s payoff? Exploratory. No registered judgment changes.

**2. Source and size.** Class P. CaSiNo, Chawla and colleagues, CC BY 4.0. Saved TP241 pre-offer forecasts from the annotated subset and assigned item values only. 389 agreements. Two partners kept together. The lower score is the smaller payoff in each pair. 2,000 paired dialogue resamples on fixed forecasts. All starts consistent with the assigned orders and both original scores enter the bounds. Each outcome is bounded separately. Brackets give the 95% interval for that endpoint. Accuracy is independent per side, with errors split equally between alternatives. The veto keeps the old deal if a person would lose.

**3. Registered quantities.**

| Named item | Bound | Share improving without loss | Share with a loss | Extra joint points | Extra points with veto |
| --- | --- | --- | --- | --- | --- |
| Accurate choices | Lower | 0.1362 [0.1054, 0.1697] | Impossible by rule | 0.3599 [0.2725, 0.4525] | 0.3599 [0.2725, 0.4525] |
| Accurate choices | Upper | 0.1774 [0.1414, 0.2134] | Impossible by rule | 0.5193 [0.4062, 0.6376] | 0.5193 [0.4062, 0.6376] |
| 90% correct | Lower | 0.1166 [0.0909, 0.1448] | 0.0778 [0.0725, 0.0833] | 0.2909 [0.2170, 0.3701] | 0.3118 [0.2389, 0.3909] |
| 90% correct | Upper | 0.1518 [0.1208, 0.1834] | 0.0965 [0.0898, 0.1032] | 0.4195 [0.3229, 0.5212] | 0.4409 [0.3445, 0.5426] |
| 75% correct | Lower | 0.0906 [0.0715, 0.1115] | 0.1812 [0.1708, 0.1918] | 0.1334 [0.0764, 0.1945] | 0.2469 [0.1922, 0.3055] |
| 75% correct | Upper | 0.1176 [0.0942, 0.1418] | 0.2229 [0.2089, 0.2363] | 0.2204 [0.1467, 0.2961] | 0.3366 [0.2642, 0.4137] |
| Top inferred from text | Lower | 0.0540 [0.0334, 0.0771] | 0.2288 [0.1877, 0.2699] | -0.2828 [-0.4473, -0.1260] | 0.1285 [0.0771, 0.1825] |
| Top inferred from text | Upper | 0.0668 [0.0437, 0.0900] | 0.3290 [0.2828, 0.3753] | -0.1825 [-0.3420, -0.0411] | 0.1748 [0.1131, 0.2416] |
| Best single swap, full information | Lower | — | — | — | 0.7866 [0.6555, 0.9254] |
| Best single swap, full information | Upper | — | — | — | 0.7969 [0.6658, 0.9357] |
| Accurate swap minus product rule, both with veto | Lower | — | — | — | 0.0630 [0.0013, 0.1247] |
| Accurate swap minus product rule, both with veto | Upper | — | — | — | 0.2224 [0.1594, 0.2892] |
| All allocations, full information | Maximum | — | — | — | 0.9229 [0.7789, 1.0694] |

**4. Verdict.** **Description.** Accurate top choices helped both sides in 13.62% to 17.74% of deals. Mean joint gain was 0.360 to 0.519 points. With text-inferred choices the mean change was negative, from −0.283 to −0.183 without a veto. At 90% accuracy someone lost points in 7.78% to 9.65% of cases before a veto.

**5. Limit.** Small stakes and assigned preferences. No one was asked to disclose a priority or accept the proposed split. The calculations hold the other information fixed. An accurate swap is safe in this scoring system because each gives up a less valuable item to get the most valuable item. That property held for all 2,304 constructed combinations. Incorrect answers remove that guarantee. Uncertainty in the starting allocation is separate from sampling uncertainty. TP241-veto raised the question of starting from the existing deal. Exchange as many of the two different named items as feasible, one for one. Leave matching names and infeasible exchanges unchanged. The reference allows the best single swap of any two items without loss. [Local design](../r43/dec21a/SWAP_2026-12-22.md).

**6. Withholding and release.** Individual records, texts, identities and fitted personal weights stay with the source. All available group statistics are reportable under DC.

**7. Tables and code.** [TP241-swap.json](../../../docs/exchange/r43/dec21a/results/TP241-swap.json) · [REGISTRATION.md](../../../docs/exchange/r43/dec21a/REGISTRATION.md) · [Report builder](../../../scripts/r48_reports.py)
