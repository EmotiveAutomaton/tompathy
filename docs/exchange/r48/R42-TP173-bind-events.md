# R42-TP173-bind-events · Which measured settings does this source supply for the added-skill calibration?

**1. Question and prediction.** Which measured settings does this source supply for the added-skill calibration? Fit the standardized score on log length and signed reader pleasantness. Use the median over scores and adjust the pleasantness weight for measured reader agreement.

**2. Source and size.** Class P. Crowd-enVENT recalled events. 27 score(s). The first binding used 2,379 complete cases at the median score.

**3. Registered quantities.**

| Outcome | Complete cases in fit | Length coefficient | Pleasantness coefficient |
| --- | --- | --- | --- |
| Agreeableness | 2379 | 0.01188171 | 0.04441329 |
| Conscientiousness | 2379 | 0.01382953 | 0.02993301 |
| Extraversion | 2379 | 0.01164825 | 0.00935721 |
| Neuroticism | 2379 | 0.02229146 | -0.02233816 |
| Openness | 2379 | 0.06651245 | 0.01195795 |
| accept_conseq | 2379 | 0.007421712 | 0.1698657 |
| attention | 2379 | -0.01980801 | -0.01504407 |
| chance_control | 2379 | -0.04225952 | -0.1061794 |
| chance_responsblt | 2379 | -0.01502982 | -0.1092482 |
| effort | 2379 | -0.04987547 | -0.2269843 |
| familiarity | 2379 | -0.01970469 | 0.0662241 |
| goal_relevance | 2379 | -0.06893782 | 0.06355449 |
| goal_support | 2379 | -0.006948909 | 0.611122 |
| intensity | 2379 | 0.06122194 | -0.06567078 |
| not_consider | 2379 | -0.08597658 | -0.5025738 |
| other_control | 2379 | 0.04362298 | -0.03348021 |
| other_responsblt | 2379 | 0.03666322 | -0.1305647 |
| pleasantness | 2379 | 0.01648447 | 0.7856168 |
| predict_conseq | 2379 | -0.06587829 | 0.1145912 |
| predict_event | 2379 | -0.06839217 | 0.1040087 |
| self_control | 2379 | -0.02548659 | 0.2558754 |
| self_responsblt | 2379 | -0.02614733 | 0.3764333 |
| social_norms | 2379 | -0.02251164 | -0.4055234 |
| standards | 2379 | -0.006567225 | -0.5492222 |
| suddenness | 2379 | 0.0004600193 | -0.3020627 |
| unpleasantness | 2379 | -0.02031199 | -0.735689 |
| urgency | 2379 | -0.03068828 | -0.0770924 |

**4. Verdict.** **source bound.** The measured agreement was 0.933284. The signed pleasantness and length weights were -0.015573 and -0.015030. The supplied simulation rejects a negative weight.

**5. Limit.** These coefficients describe the calibration design. A source margin requires a completed simulation at the registered score count. Original held-out comparison and separate agreement sample.

**6. Withholding and release.** Individual records, texts, identities and fitted personal weights stay with the source. All available group statistics are reportable under DC.

**7. Tables and code.** [TP173-bind-events.json](../../../docs/exchange/r42/block-33/results/TP173-bind-events.json) · [w39_week42_topup_shapes.py](../../../scripts/w39_week42_topup_shapes.py) · [R42-TP160-events.md](../../../docs/exchange/r48/R42-TP160-events.md) · [Report builder](../../../scripts/r48_reports.py)
