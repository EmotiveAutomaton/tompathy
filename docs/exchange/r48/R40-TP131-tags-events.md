# R40-TP131-tags-events · Which chat-to-event matrix verdicts change when tag directions are retained?

**1. Question and prediction.** Which chat-to-event matrix verdicts change when tag directions are retained? Repeat all four original comparisons with the tag directions retained.

**2. Source and size.** Class P. EmpatheticDialogues chat situations (CC BY-NC) and Crowd-enVENT recalled events (CC BY 4.0). 27 reader and channel fits with 108 verdict comparisons.

**3. Registered quantities.**

| Reader/channel | Chat fit | Event test | Additive | Product | Free | Changed verdicts |
| --- | --- | --- | --- | --- | --- | --- |
| B/CARE | 16739 | 4467 | 0.1688 | 0.1760 | 0.1728 | free_beats_prod (missed → undecided) |
| B/DISGUST | 16739 | 4467 | 0.4599 | 0.4627 | 0.4686 | prod_beats_add (undecided → met) |
| B/FEAR | 16739 | 4467 | 0.4515 | 0.4466 | 0.4488 | free_beats_prod (met → undecided), prod_about_as_well (missed → undecided) |
| B/LUST | 16739 | 4467 | 0.1538 | 0.1466 | 0.1592 | free_beats_prod (undecided → met), prod_about_as_well (undecided → missed) |
| B/PLAY | 16739 | 4467 | 0.1800 | 0.1801 | 0.1691 | free_beats_prod (met → undecided), prod_about_as_well (undecided → met) |
| B/PRIDE | 16739 | 4467 | 0.5420 | 0.5421 | 0.5405 | free_beats_add (met → undecided), prod_about_as_well (undecided → met), prod_beats_add (met → undecided) |
| B/RAGE | 16739 | 4467 | 0.4843 | 0.4857 | 0.4909 | free_beats_add (undecided → met), free_beats_prod (undecided → met), prod_about_as_well (met → undecided) |
| B/SADNESS | 16739 | 4467 | 0.4380 | 0.4352 | 0.4279 | free_beats_prod (met → missed), prod_about_as_well (missed → met) |
| B/SEEKING | 16739 | 4467 | 0.3388 | 0.3435 | 0.3255 | none |
| W/CARE | 17092 | 4730 | 0.1412 | 0.1133 | 0.1474 | none |
| W/DISGUST | 17092 | 4730 | 0.4609 | 0.4649 | 0.4684 | none |
| W/FEAR | 17092 | 4730 | 0.4347 | 0.4209 | 0.4264 | none |
| W/LUST | 17092 | 4730 | 0.1341 | 0.1341 | 0.1484 | prod_about_as_well (undecided → missed) |
| W/PLAY | 17092 | 4730 | 0.1840 | 0.1796 | 0.1712 | free_beats_add (undecided → missed), prod_about_as_well (undecided → met), prod_beats_add (met → missed) |
| W/PRIDE | 17092 | 4730 | 0.5263 | 0.5263 | 0.5266 | free_beats_add (missed → undecided), prod_beats_add (missed → undecided) |
| W/RAGE | 17092 | 4730 | 0.4924 | 0.4894 | 0.4885 | free_beats_add (undecided → missed), free_beats_prod (missed → undecided), prod_beats_add (met → missed) |
| W/SADNESS | 17092 | 4730 | 0.4414 | 0.4418 | 0.4399 | free_beats_add (met → undecided), free_beats_prod (met → undecided), prod_about_as_well (missed → met) |
| W/SEEKING | 17092 | 4730 | 0.2804 | 0.2923 | 0.2826 | prod_beats_add (undecided → met) |
| agreed/CARE | 6976 | 2265 | 0.1405 | 0.1154 | 0.1609 | free_beats_add (undecided → met) |
| agreed/DISGUST | 6976 | 2265 | 0.5164 | 0.5188 | 0.5298 | prod_beats_add (met → undecided) |
| agreed/FEAR | 6976 | 2265 | 0.5184 | 0.5201 | 0.5331 | free_beats_add (missed → met), prod_about_as_well (missed → undecided), prod_beats_add (missed → undecided) |
| agreed/LUST | 6976 | 2265 | 0.1387 | 0.1322 | 0.1473 | free_beats_prod (undecided → met), prod_about_as_well (undecided → missed) |
| agreed/PLAY | 6976 | 2265 | 0.1966 | 0.1988 | 0.1806 | prod_beats_add (undecided → met) |
| agreed/PRIDE | 6976 | 2265 | 0.5824 | 0.5835 | 0.5790 | prod_beats_add (undecided → met) |
| agreed/RAGE | 6976 | 2265 | 0.5135 | 0.5144 | 0.5173 | free_beats_add (undecided → met), free_beats_prod (undecided → met) |
| agreed/SADNESS | 6976 | 2265 | 0.4833 | 0.4740 | 0.4748 | free_beats_add (met → undecided), prod_beats_add (met → missed) |
| agreed/SEEKING | 6976 | 2265 | 0.3154 | 0.3146 | 0.2935 | none |

Skills are held-out Spearman correlations. The aggregate gives the skills, intervals and individual verdicts. The independent additive control matched in 27/27 fits.

**4. Verdict.** **descriptive.** 42 of 108 event matrix verdicts changed when tag directions were retained.

**5. Limit.** The event comparison changes the tag directions only. Intervals hold fitted weights fixed.

**6. Withholding and release.** Individual records, texts, identities and fitted personal weights stay with the source. All available group statistics are reportable under DC.

**7. Tables and code.** [TP131-tags-events.json](../../../docs/exchange/r40/block-26/results/TP131-tags-events.json) · [w39_leg40.py](../../../scripts/w39_leg40.py) · [w39_leg40_matrix_variants.py](../../../scripts/w39_leg40_matrix_variants.py) · [Report builder](../../../scripts/r48_reports.py)
