# R44-TP247-repair · Does concrete repair reduce later expressed anger more than warmth?

**1. Question and registration.** Does concrete repair reduce later expressed anger more than warmth? Registered negative direction, direct replies only. The earlier overall warmth study is separate.

**2. Sample and exclusions.** Wikipedia Talk Corpus via ConvoKit, CC BY-SA 4.0. Frozen Q33 and Q80/81/93 readings. 1,530 triples from 1,134 writers. The coefficient is the adjusted action-minus-warmth difference in the following text score. Intervals use 2,000 whole-writer refits.

**3. Calibration.** Shuffle 4/100, quotation 0/100, activity 2/100. First detectable planted drop .20 SD.

**4. Result.** **Missed.** The difference was +.00347 [−.00972, +.01665]. Raw cooling tail .71314 and Holm 1. Reductions beyond .00972 lie below this interval.

| Comparison | Estimate | 95% lower | 95% upper |
| --- | --- | --- | --- |
| all | 0.003465851 | -0.009715716 | 0.01664731 |
| plain | 0.0004941256 | -0.01178572 | 0.01359157 |
| activity | 0.005030411 | -0.007526189 | 0.01784899 |
| interaction | -0.005911189 | -0.0336903 | 0.02204679 |

**5. Competing explanations.** The full model controls initial anger, pleasantness, log length, returning sender and log delay. Plain controls length and pleasantness. Activity adds posting history. Interaction estimates the difference by sender continuity.

**6. Engine decision.** No reason to replace acknowledgment with a repair-only rule.

**7. Scope.** Writers choose when to concede, and a score reads expression rather than emotion.

[TP247-repair.json](../../../docs/exchange/r44/dec22a/results/TP247-repair.json) · [REGISTRATION.md](../../../docs/exchange/r44/dec22a/REGISTRATION.md) · [Report builder](../../../scripts/r48_reports.py)
