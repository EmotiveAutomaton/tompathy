# R40-TP132-matrix-reverse · How often do the successful event-to-chat matrix comparisons survive shuffling?

**1. Question and prediction.** How often do the successful event-to-chat matrix comparisons survive shuffling? Refit each eligible comparison after 200 independent within-source permutations of the criterion.

**2. Source and size.** Class P. EmpatheticDialogues chat situations (CC BY-NC) and Crowd-enVENT recalled events (CC BY 4.0). 42 original successful comparisons. Each has 200 shuffled fits.

**3. Registered quantities.**

| Reader/channel | Comparison | Met | Missed | Undecided | Void |
| --- | --- | --- | --- | --- | --- |
| B/CARE | free_beats_prod | 62 | 67 | 71 | 0 |
| B/FEAR | prod_about_as_well | 94 | 24 | 82 | 0 |
| B/FEAR | prod_about_as_well_strict | 86 | 33 | 81 | 0 |
| B/LUST | prod_beats_add | 55 | 72 | 73 | 0 |
| B/PLAY | prod_about_as_well | 74 | 33 | 93 | 0 |
| B/PLAY | prod_about_as_well_strict | 63 | 41 | 96 | 0 |
| B/PRIDE | prod_about_as_well | 139 | 11 | 50 | 0 |
| B/RAGE | prod_about_as_well | 161 | 4 | 35 | 0 |
| B/RAGE | prod_about_as_well_strict | 152 | 5 | 43 | 0 |
| B/RAGE | prod_beats_add | 39 | 100 | 61 | 0 |
| B/SADNESS | free_beats_prod | 41 | 102 | 57 | 0 |
| B/SEEKING | prod_about_as_well | 104 | 37 | 59 | 0 |
| B/SEEKING | prod_about_as_well_strict | 100 | 37 | 63 | 0 |
| B/SEEKING | prod_beats_add | 53 | 75 | 72 | 0 |
| W/CARE | free_beats_prod | 47 | 78 | 75 | 0 |
| W/DISGUST | prod_about_as_well | 155 | 18 | 27 | 0 |
| W/DISGUST | prod_about_as_well_strict | 151 | 19 | 30 | 0 |
| W/DISGUST | prod_beats_add | 49 | 101 | 50 | 0 |
| W/LUST | free_beats_add | 27 | 125 | 48 | 0 |
| W/LUST | free_beats_prod | 36 | 121 | 43 | 0 |
| W/PRIDE | prod_about_as_well | 130 | 21 | 49 | 0 |
| W/PRIDE | prod_about_as_well_strict | 120 | 29 | 51 | 0 |
| W/RAGE | prod_about_as_well | 156 | 11 | 33 | 0 |
| W/RAGE | prod_about_as_well_strict | 151 | 11 | 38 | 0 |
| W/SADNESS | free_beats_add | 29 | 138 | 33 | 0 |
| W/SADNESS | free_beats_prod | 31 | 119 | 50 | 0 |
| W/SADNESS | prod_beats_add | 62 | 94 | 44 | 0 |
| W/SEEKING | prod_about_as_well | 120 | 42 | 38 | 0 |
| W/SEEKING | prod_about_as_well_strict | 111 | 45 | 44 | 0 |
| agreed/CARE | free_beats_add | 35 | 102 | 63 | 0 |
| agreed/CARE | free_beats_prod | 54 | 66 | 80 | 0 |
| agreed/DISGUST | prod_beats_add | 55 | 93 | 52 | 0 |
| agreed/FEAR | prod_about_as_well | 91 | 30 | 79 | 0 |
| agreed/FEAR | prod_about_as_well_strict | 83 | 32 | 85 | 0 |
| agreed/LUST | prod_about_as_well | 94 | 59 | 47 | 0 |
| agreed/LUST | prod_about_as_well_strict | 92 | 62 | 46 | 0 |
| agreed/RAGE | prod_about_as_well | 141 | 14 | 45 | 0 |
| agreed/RAGE | prod_about_as_well_strict | 133 | 16 | 51 | 0 |
| agreed/SADNESS | free_beats_add | 28 | 127 | 45 | 0 |
| agreed/SADNESS | free_beats_prod | 39 | 110 | 51 | 0 |
| agreed/SEEKING | prod_about_as_well | 92 | 41 | 67 | 0 |
| agreed/SEEKING | prod_about_as_well_strict | 89 | 42 | 69 | 0 |

**4. Verdict.** **shuffle control.** The same 200 source-specific shuffles apply to all readers and channels. Exchange whole writer outcome blocks between writers with the same number of rows, preserve row order within each writer, and refit every model. The comparison limits, 2,000 writer resamples and original margin stay fixed.

**5. Limit.** A shuffle breaks the tie to the criterion and keeps everything else, so it says how often the form says met by itself and nothing about why a real met arose. Writers without another block of their size retain their outcomes.

**6. Withholding and release.** Individual records, texts, identities and fitted personal weights stay with the source. All available group statistics are reportable under DC.

**7. Tables and code.** [TP132-matrix-reverse.json](../../../docs/exchange/r40/block-30/results/TP132-matrix-reverse.json) · [w39_leg40.py](../../../scripts/w39_leg40.py) · [w39_leg40_matrix_shuffles.py](../../../scripts/w39_leg40_matrix_shuffles.py) · [Report builder](../../../scripts/r48_reports.py)
