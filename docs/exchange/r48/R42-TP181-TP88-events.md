# R42-TP181-TP88-events · Do tags still distinguish marked needs within the same feeling after text adjustment?

**1. Question and prediction.** Do tags still distinguish marked needs within the same feeling after text adjustment? Repeat the original rank AUC within the assigned feeling, counting ties as one half. Remove the prediction from length and signed pleasantness in five writer-disjoint folds, with a unit ridge. The source tag scales, 1,000 rotation seeds, pair weights, minimum of 200 named reports and original criteria stay fixed.

**2. Source and size.** Class P. Crowd-enVENT, CC BY 4.0. B supplied the original need marks. 6,597 valid marks of 6,600 texts, from 2,379 writers in the valid rows. Each reported comparison requires 200 named reports.

**3. Registered quantities.**

| Named need | Reports named | Within-feeling pairs | Highest mapped scores | Own leads above band |
| --- | --- | --- | --- | --- |
| belonging | 970 | 407740 | belonging | True |
| body | 1920 | 595466 | body | True |
| competence | 1039 | 427864 | competence | unavailable |
| meaning | 248 | 122450 | competence | unavailable |
| money | 484 | 229887 | meaning | unavailable |
| respect | 814 | 329693 | respect | True |
| romance | 577 | 264699 | belonging | unavailable |

**4. Verdict.** **partial.** Own mapped scores above the rotation band and highest in the row: belonging, body, respect.

**5. Limit.** One panel of the original audit. B supplied the need target and the signed pleasantness control. Within-feeling AUCs are separate from the descriptive full-source prediction comparison. Chat still awaits the paired B reading. Max original point replay difference 0. Predictive source margins 0.063586 and 0.054641. This event panel cannot decide the original two-source rule.

**6. Withholding and release.** Individual records, texts, identities and fitted personal weights stay with the source. All available group statistics are reportable under DC.

**7. Tables and code.** [TP181-TP88-events.json](../../../docs/exchange/r42/block-51/results/TP181-TP88-events.json) · [TP88-discrimination.md](../../../docs/exchange/r48/TP88-discrimination.md) · [w39_week42_need_auc.py](../../../scripts/w39_week42_need_auc.py) · [TP181-TP88-events-orientations.csv](../../../docs/exchange/r42/block-51/tables/TP181-TP88-events-orientations.csv) · [TP181-TP88-events-prediction.csv](../../../docs/exchange/r42/block-51/tables/TP181-TP88-events-prediction.csv) · [Report builder](../../../scripts/r48_reports.py)
