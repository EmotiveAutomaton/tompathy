# R40-TP132-tags-reverse · How often do the tag-retained event-to-chat comparisons survive shuffling?

**1. Question and prediction.** How often do the tag-retained event-to-chat comparisons survive shuffling? Refit each eligible comparison after 200 independent within-source permutations of the criterion.

**2. Source and size.** Class P. EmpatheticDialogues chat situations (CC BY-NC) and Crowd-enVENT recalled events (CC BY 4.0). 51 original successful comparisons. Each has 200 shuffled fits.

**3. Registered quantities.**

| Reader/channel | Comparison | Met | Missed | Undecided | Void |
| --- | --- | --- | --- | --- | --- |
| B/CARE | free_beats_prod | 68 | 65 | 67 | 0 |
| B/FEAR | prod_about_as_well | 104 | 27 | 69 | 0 |
| B/FEAR | prod_about_as_well_strict | 94 | 31 | 75 | 0 |
| B/LUST | prod_about_as_well | 109 | 36 | 55 | 0 |
| B/LUST | prod_about_as_well_strict | 100 | 40 | 60 | 0 |
| B/PLAY | prod_about_as_well | 61 | 47 | 92 | 0 |
| B/PLAY | prod_about_as_well_strict | 49 | 58 | 93 | 0 |
| B/PLAY | prod_beats_add | 53 | 61 | 86 | 0 |
| B/PRIDE | prod_about_as_well | 142 | 13 | 45 | 0 |
| B/RAGE | prod_about_as_well | 153 | 6 | 41 | 0 |
| B/RAGE | prod_about_as_well_strict | 148 | 9 | 43 | 0 |
| B/RAGE | prod_beats_add | 36 | 106 | 58 | 0 |
| B/SADNESS | free_beats_prod | 41 | 109 | 50 | 0 |
| B/SEEKING | prod_about_as_well | 115 | 29 | 56 | 0 |
| B/SEEKING | prod_about_as_well_strict | 113 | 32 | 55 | 0 |
| W/CARE | free_beats_add | 36 | 94 | 70 | 0 |
| W/CARE | free_beats_prod | 54 | 69 | 77 | 0 |
| W/CARE | prod_beats_add | 46 | 82 | 72 | 0 |
| W/DISGUST | prod_about_as_well | 151 | 21 | 28 | 0 |
| W/DISGUST | prod_about_as_well_strict | 147 | 23 | 30 | 0 |
| W/DISGUST | prod_beats_add | 37 | 101 | 62 | 0 |
| W/FEAR | prod_about_as_well | 116 | 36 | 48 | 0 |
| W/LUST | free_beats_add | 33 | 125 | 42 | 0 |
| W/LUST | free_beats_prod | 46 | 108 | 46 | 0 |
| W/PLAY | free_beats_add | 67 | 53 | 80 | 0 |
| W/PLAY | free_beats_prod | 60 | 65 | 75 | 0 |
| W/PRIDE | prod_about_as_well | 138 | 22 | 40 | 0 |
| W/PRIDE | prod_about_as_well_strict | 132 | 26 | 42 | 0 |
| W/RAGE | prod_about_as_well | 159 | 10 | 31 | 0 |
| W/RAGE | prod_about_as_well_strict | 152 | 13 | 35 | 0 |
| W/SADNESS | free_beats_add | 28 | 142 | 30 | 0 |
| W/SADNESS | free_beats_prod | 33 | 116 | 51 | 0 |
| W/SEEKING | prod_about_as_well | 135 | 26 | 39 | 0 |
| agreed/CARE | free_beats_add | 28 | 108 | 64 | 0 |
| agreed/CARE | free_beats_prod | 55 | 73 | 72 | 0 |
| agreed/CARE | prod_beats_add | 38 | 92 | 70 | 0 |
| agreed/DISGUST | prod_about_as_well | 140 | 17 | 43 | 0 |
| agreed/FEAR | prod_about_as_well | 87 | 34 | 79 | 0 |
| agreed/LUST | free_beats_add | 37 | 96 | 67 | 0 |
| agreed/LUST | prod_beats_add | 54 | 90 | 56 | 0 |
| agreed/PRIDE | prod_about_as_well | 119 | 15 | 66 | 0 |
| agreed/PRIDE | prod_beats_add | 53 | 74 | 73 | 0 |
| agreed/RAGE | prod_about_as_well | 139 | 14 | 47 | 0 |
| agreed/RAGE | prod_about_as_well_strict | 135 | 17 | 48 | 0 |
| agreed/RAGE | prod_beats_add | 36 | 114 | 50 | 0 |
| agreed/SADNESS | free_beats_add | 28 | 125 | 47 | 0 |
| agreed/SADNESS | free_beats_prod | 40 | 101 | 59 | 0 |
| agreed/SADNESS | prod_beats_add | 52 | 98 | 50 | 0 |
| agreed/SEEKING | prod_about_as_well | 125 | 28 | 47 | 0 |
| agreed/SEEKING | prod_about_as_well_strict | 121 | 31 | 48 | 0 |
| agreed/SEEKING | prod_beats_add | 59 | 61 | 80 | 0 |

**4. Verdict.** **shuffle control.** The same 200 source-specific shuffles apply to all readers and channels. Exchange whole writer outcome blocks between writers with the same number of rows, preserve row order within each writer, and refit every model. The comparison limits, 2,000 writer resamples and original margin stay fixed.

**5. Limit.** A shuffle breaks the tie to the criterion and keeps everything else, so it says how often the form says met by itself and nothing about why a real met arose. Writers without another block of their size retain their outcomes.

**6. Withholding and release.** Individual records, texts, identities and fitted personal weights stay with the source. All available group statistics are reportable under DC.

**7. Tables and code.** [TP132-tags-reverse.json](../../../docs/exchange/r40/block-37/results/TP132-tags-reverse.json) · [w39_leg40.py](../../../scripts/w39_leg40.py) · [w39_leg40_matrix_shuffles.py](../../../scripts/w39_leg40_matrix_shuffles.py) · [Report builder](../../../scripts/r48_reports.py)
