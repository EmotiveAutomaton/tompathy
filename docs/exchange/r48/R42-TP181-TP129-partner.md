# R42-TP181-TP129-partner · Does PLAY predict how much the other negotiator likes their partner after adjustment?

**1. Question and prediction.** Does PLAY predict how much the other negotiator likes their partner after adjustment? Residualize on word count and signed pleasantness across dialogue folds. Compare the adjusted Spearman correlation with 200 rotations. Fit the points adjustment to training dialogues for out-of-fold prediction.

**2. Source and size.** Class P. CaSiNo ordinary negotiation turns and post-dialogue partner liking. 11,919 turns, 2,060 roles in 1,030 dialogues.

**3. Registered quantities.**

| Quantity | Estimate | Lower | Upper |
| --- | --- | --- | --- |
| Adjusted rank association | 0.0647605 | 0.0257779 | 0.1079908 |
| Rotation band | unavailable | -0.05622584 | 0.06573229 |
| adds | 0.003357181 | -0.002151929 | 0.009253346 |
| combined | 0.3223989 | 0.2788927 | 0.3692192 |
| lead | -0.2015065 | -0.2494362 | -0.1502146 |
| length | -0.01153608 | -0.06683656 | 0.04315059 |
| plain | 0.3190418 | 0.2744847 | 0.3663156 |
| play | 0.1175353 | 0.08327258 | 0.1515364 |

**4. Verdict.** **undecided.** Adjusted association 0.06476 falls inside the rotation band. Added predictive skill 0.00336 (95% interval -0.00215 to 0.00925).

**5. Limit.** Participants may recur across dialogues. The stored raw Pearson coefficient and the parent rank coefficient measure different quantities. The parent rank association was 0.16337. Ordinary and corrected lead margins were 0.077473 and 0.095188.

**6. Withholding and release.** Individual records, texts, identities and fitted personal weights stay with the source. All available group statistics are reportable under DC.

**7. Tables and code.** [TP181-TP129-partner.json](../../../docs/exchange/r42/block-52/results/TP181-TP129-partner.json) · [w39_week42_liking.py](../../../scripts/w39_week42_liking.py) · [Report builder](../../../scripts/r48_reports.py)
