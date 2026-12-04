# R40-TP132-matrix-events · How often do the successful chat-to-events matrix comparisons meet their original rules after shuffling?

**1. Question and prediction.** How often do the successful chat-to-events matrix comparisons meet their original rules after shuffling? Refit each eligible comparison after 200 independent within-source permutations of the criterion.

**2. Source and size.** Class P. EmpatheticDialogues chat situations (CC BY-NC) and Crowd-enVENT recalled events (CC BY 4.0). 34 original successful comparisons. Each has 200 shuffled fits.

**3. Registered quantities.**

| Reader/channel | Comparison | Met | Missed | Undecided | Void |
| --- | --- | --- | --- | --- | --- |
| B/CARE | prod_about_as_well | 55 | 0 | 145 | 0 |
| B/CARE | prod_beats_add | 1 | 3 | 196 | 0 |
| B/DISGUST | free_beats_add | 1 | 3 | 196 | 0 |
| B/DISGUST | free_beats_prod | 4 | 4 | 192 | 0 |
| B/FEAR | free_beats_prod | 7 | 9 | 184 | 0 |
| B/PLAY | free_beats_prod | 6 | 3 | 191 | 0 |
| B/PRIDE | free_beats_add | 2 | 10 | 188 | 0 |
| B/PRIDE | prod_beats_add | 8 | 6 | 186 | 0 |
| B/RAGE | prod_about_as_well | 85 | 0 | 115 | 0 |
| B/SADNESS | free_beats_prod | 14 | 3 | 183 | 0 |
| B/SEEKING | prod_about_as_well | 55 | 0 | 145 | 0 |
| B/SEEKING | prod_beats_add | 11 | 2 | 187 | 0 |
| W/CARE | free_beats_prod | 13 | 0 | 187 | 0 |
| W/DISGUST | free_beats_add | 4 | 5 | 191 | 0 |
| W/DISGUST | free_beats_prod | 7 | 3 | 190 | 0 |
| W/DISGUST | prod_beats_add | 1 | 8 | 191 | 0 |
| W/LUST | free_beats_add | 7 | 7 | 186 | 0 |
| W/LUST | free_beats_prod | 5 | 5 | 190 | 0 |
| W/PLAY | prod_beats_add | 11 | 9 | 180 | 0 |
| W/PRIDE | prod_about_as_well | 75 | 0 | 125 | 0 |
| W/RAGE | prod_about_as_well | 69 | 0 | 131 | 0 |
| W/RAGE | prod_beats_add | 5 | 3 | 192 | 0 |
| W/SADNESS | free_beats_add | 15 | 0 | 185 | 0 |
| W/SADNESS | free_beats_prod | 15 | 1 | 184 | 0 |
| W/SEEKING | prod_about_as_well | 82 | 0 | 118 | 0 |
| agreed/CARE | free_beats_prod | 13 | 4 | 183 | 0 |
| agreed/DISGUST | free_beats_add | 1 | 15 | 184 | 0 |
| agreed/DISGUST | free_beats_prod | 1 | 11 | 188 | 0 |
| agreed/DISGUST | prod_beats_add | 3 | 6 | 191 | 0 |
| agreed/FEAR | free_beats_prod | 4 | 6 | 190 | 0 |
| agreed/PRIDE | prod_about_as_well | 11 | 0 | 189 | 0 |
| agreed/SADNESS | free_beats_add | 9 | 5 | 186 | 0 |
| agreed/SADNESS | prod_beats_add | 15 | 4 | 181 | 0 |
| agreed/SEEKING | prod_about_as_well | 30 | 0 | 170 | 0 |

**4. Verdict.** **shuffle control.** The same 200 source-specific shuffles apply to all readers and channels. Exchange whole writer outcome blocks between writers with the same number of rows, preserve row order within each writer, and refit every model. The comparison limits, 2,000 writer resamples and original margin stay fixed.

**5. Limit.** A shuffle breaks the tie to the criterion and keeps everything else, so it says how often the form says met by itself and nothing about why a real met arose. Writers without another block of their size retain their outcomes.

**6. Withholding and release.** Individual records, texts, identities and fitted personal weights stay with the source. All available group statistics are reportable under DC.

**7. Tables and code.** [TP132-matrix-events.json](../../../docs/exchange/r40/block-19/results/TP132-matrix-events.json) · [w39_leg40.py](../../../scripts/w39_leg40.py) · [w39_leg40_matrix_shuffles.py](../../../scripts/w39_leg40_matrix_shuffles.py) · [Report builder](../../../scripts/r48_reports.py)
