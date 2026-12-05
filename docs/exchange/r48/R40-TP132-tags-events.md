# R40-TP132-tags-events · How often do the tag-retained chat-to-event comparisons survive shuffling?

**1. Question and prediction.** How often do the tag-retained chat-to-event comparisons survive shuffling? Refit each eligible comparison after 200 independent within-source permutations of the criterion.

**2. Source and size.** Class P. EmpatheticDialogues chat situations (CC BY-NC) and Crowd-enVENT recalled events (CC BY 4.0). 38 original successful comparisons. Each has 200 shuffled fits.

**3. Registered quantities.**

| Reader/channel | Comparison | Met | Missed | Undecided | Void |
| --- | --- | --- | --- | --- | --- |
| B/CARE | prod_about_as_well | 54 | 0 | 146 | 0 |
| B/CARE | prod_beats_add | 8 | 4 | 188 | 0 |
| B/DISGUST | free_beats_add | 5 | 3 | 192 | 0 |
| B/DISGUST | free_beats_prod | 5 | 2 | 193 | 0 |
| B/DISGUST | prod_beats_add | 1 | 4 | 195 | 0 |
| B/LUST | free_beats_prod | 10 | 1 | 189 | 0 |
| B/PLAY | prod_about_as_well | 22 | 0 | 178 | 0 |
| B/PRIDE | prod_about_as_well | 145 | 0 | 55 | 0 |
| B/RAGE | free_beats_add | 7 | 6 | 187 | 0 |
| B/RAGE | free_beats_prod | 3 | 7 | 190 | 0 |
| B/SADNESS | prod_about_as_well | 70 | 1 | 129 | 0 |
| B/SEEKING | prod_about_as_well | 70 | 0 | 130 | 0 |
| B/SEEKING | prod_beats_add | 11 | 2 | 187 | 0 |
| W/CARE | free_beats_prod | 22 | 0 | 178 | 0 |
| W/DISGUST | free_beats_add | 2 | 3 | 195 | 0 |
| W/DISGUST | free_beats_prod | 3 | 2 | 195 | 0 |
| W/DISGUST | prod_beats_add | 2 | 8 | 190 | 0 |
| W/LUST | free_beats_add | 13 | 5 | 182 | 0 |
| W/LUST | free_beats_prod | 20 | 4 | 176 | 0 |
| W/PLAY | prod_about_as_well | 30 | 0 | 170 | 0 |
| W/PRIDE | prod_about_as_well | 76 | 0 | 124 | 0 |
| W/RAGE | prod_about_as_well | 87 | 0 | 113 | 0 |
| W/SADNESS | prod_about_as_well | 36 | 0 | 164 | 0 |
| W/SEEKING | prod_about_as_well | 82 | 0 | 118 | 0 |
| W/SEEKING | prod_beats_add | 7 | 5 | 188 | 0 |
| agreed/CARE | free_beats_add | 6 | 2 | 192 | 0 |
| agreed/CARE | free_beats_prod | 10 | 3 | 187 | 0 |
| agreed/DISGUST | free_beats_add | 0 | 7 | 193 | 0 |
| agreed/DISGUST | free_beats_prod | 0 | 8 | 192 | 0 |
| agreed/FEAR | free_beats_add | 1 | 8 | 191 | 0 |
| agreed/FEAR | free_beats_prod | 0 | 6 | 194 | 0 |
| agreed/LUST | free_beats_prod | 10 | 0 | 190 | 0 |
| agreed/PLAY | prod_beats_add | 14 | 8 | 178 | 0 |
| agreed/PRIDE | prod_about_as_well | 25 | 0 | 175 | 0 |
| agreed/PRIDE | prod_beats_add | 8 | 2 | 190 | 0 |
| agreed/RAGE | free_beats_add | 4 | 3 | 193 | 0 |
| agreed/RAGE | free_beats_prod | 5 | 6 | 189 | 0 |
| agreed/SEEKING | prod_about_as_well | 36 | 0 | 164 | 0 |

**4. Verdict.** **shuffle control.** The same 200 source-specific shuffles apply to all readers and channels. Exchange whole writer outcome blocks between writers with the same number of rows, preserve row order within each writer, and refit every model. The comparison limits, 2,000 writer resamples and original margin stay fixed.

**5. Limit.** A shuffle breaks the tie to the criterion and keeps everything else, so it says how often the form says met by itself and nothing about why a real met arose. Writers without another block of their size retain their outcomes.

**6. Withholding and release.** Individual records, texts, identities and fitted personal weights stay with the source. All available group statistics are reportable under DC.

**7. Tables and code.** [TP132-tags-events.json](../../../docs/exchange/r40/block-37/results/TP132-tags-events.json) · [w39_leg40.py](../../../scripts/w39_leg40.py) · [w39_leg40_matrix_shuffles.py](../../../scripts/w39_leg40_matrix_shuffles.py) · [Report builder](../../../scripts/r48_reports.py)
