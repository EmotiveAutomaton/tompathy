# R41-TP159-TP136-channels · Are the observed channel forecast gains unusual among rotated channel directions?

**1. Question and prediction.** Are the observed channel forecast gains unusual among rotated channel directions? Compare each saved parent statistic with its band from 200 joint rotations.

**2. Source and size.** Class P. Open Blog Authorship Corpus and its frozen channel head. 520 eligible writers. The parent predictions span 138,833 openings.

**3. Registered quantities.**

| Measure | Observed | Rotation 2.5% | Rotation 97.5% | Draws | Position |
| --- | --- | --- | --- | --- | --- |
| adds_to_last | 0.5352708 | 0.4686905 | 0.5901651 | 200 | inside |
| first_step | 0.0003065535 | 0.0002093568 | 0.0006578628 | 200 | inside |
| growth | 0.02420803 | -0.5215937 | 1.34659 | 200 | inside |
| own_minus_community | 0.275967 | 0.2012369 | 0.3368122 | 200 | inside |
| own_minus_stranger | 0.6482987 | 0.5035718 | 0.7508537 | 200 | inside |

**4. Verdict.** **descriptive control.** Both own-history gains fell inside their rotation bands.

**5. Limit.** The same orthogonal rotation acts on the active channel directions, including PRIDE. Constant columns and biases are retained. A statistic missing on any draw has no full 200-draw band. Separate simulations left drift unresolved. The parent is the dated channel forecast on the same openings.

**6. Withholding and release.** Individual records, texts, identities and fitted personal weights stay with the source. All available group statistics are reportable under DC.

**7. Tables and code.** [TP159-TP136-channels.json](../../../docs/exchange/r41/block-23/results/TP159-TP136-channels.json) · [w39_week41_setpoint_rotation.py](../../../scripts/w39_week41_setpoint_rotation.py) · [Report builder](../../../scripts/r48_reports.py)
