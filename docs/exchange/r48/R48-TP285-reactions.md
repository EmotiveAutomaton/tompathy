# R48-TP285-reactions · Does the previous response improve the next prediction over both controls?

**1. Question and registration.** Does the previous response improve the next prediction over both controls? The observed reaction should lower log loss against the opening and an equally long unrelated reply.

**2. Sample and exclusions.** Community Alignment and PRISM choice menus and AnnoMI next-client votes. Three additional workstation panels remain private. 19,110 of 24,000 Community menus, 17,697 of 17,935 eligible PRISM transitions and 4,540 of 4,651 AnnoMI triples had matched donors.

**3. Calibration.** Use five disjoint group folds. Match within fold in another group by exact word count. Give groups equal mass and draw 2,000 paired samples. Positive values favor the actual reaction. The reversed D4 anchor was excluded.

**4. Result.** **Description.** No Spark panel beat both controls. On PRISM the actual response lost 0.00216 nats against opening alone [−0.00314, −0.00116].

| Panel | Matched | Groups | Unmatched | Gain vs solo [95% interval] | Gain vs stranger [95% interval] |
| --- | --- | --- | --- | --- | --- |
| annomi | 4540 | 133 | 111 | -0.000047 [-0.002706, +0.002655] | +0.000887 [-0.001881, +0.003830] |
| community | 19110 | 135 | 4890 | -0.021442 [-0.052405, +0.009212] | +0.050931 [-0.012347, +0.137847] |
| prism | 17697 | 1036 | 238 | -0.002164 [-0.003137, -0.001156] | -0.000607 [-0.001997, +0.000823] |

**5. Competing explanations.** The 27,029 reconstructed PRISM menus lost 8,078 without predecessors, 776 ambiguous choices and 240 without distinct alternatives before donor matching. Word counts do not match topic.

**6. Engine decision.** Keep the estimates separate. The opening identity check is zero by construction.

**7. Scope.** Gains use equal group mass. The stored row-average losses have different weights. No causal effect of replying follows.

[TP285-reactions.json](../../../docs/exchange/r48/dec29a/results/TP285-reactions.json) · [REGISTRATION.md](../../../docs/exchange/r48/dec29a/REGISTRATION.md) · [GPT_PREFLIGHT_REVIEW.md](../../../docs/exchange/r48/dec29a/GPT_PREFLIGHT_REVIEW.md) · [Report builder](../../../scripts/r48_reports.py)
