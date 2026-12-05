# R40-TP132-tags-stories · How often do tag-retained chat-to-story comparisons pass after shuffling?

**1. Question and prediction.** How often do tag-retained chat-to-story comparisons pass after shuffling? Refit each eligible comparison after 200 independent within-source permutations of the criterion.

**2. Source and size.** Class P. EmpatheticDialogues chat situations (CC BY-NC) and recalled Hippocorpus stories (held release, no licence stated). 28 original successful comparisons. Each has 200 shuffled fits.

**3. Registered quantities.**

| Reader/channel | Comparison | Met | Missed | Undecided | Void |
| --- | --- | --- | --- | --- | --- |
| B/CARE | prod_about_as_well | 77 | 0 | 123 | 0 |
| B/DISGUST | free_beats_add | 13 | 8 | 179 | 0 |
| B/DISGUST | free_beats_prod | 15 | 4 | 181 | 0 |
| B/FEAR | prod_about_as_well | 49 | 0 | 151 | 0 |
| B/LUST | prod_about_as_well | 42 | 1 | 157 | 0 |
| B/PRIDE | prod_about_as_well | 114 | 0 | 86 | 0 |
| B/RAGE | prod_about_as_well | 103 | 0 | 97 | 0 |
| B/RAGE | prod_beats_add | 16 | 11 | 173 | 0 |
| B/SEEKING | prod_about_as_well | 32 | 2 | 166 | 0 |
| W/CARE | free_beats_prod | 35 | 1 | 164 | 0 |
| W/DISGUST | prod_about_as_well | 52 | 0 | 148 | 0 |
| W/FEAR | free_beats_prod | 6 | 2 | 192 | 0 |
| W/LUST | free_beats_prod | 14 | 1 | 185 | 0 |
| W/PLAY | prod_about_as_well | 12 | 2 | 186 | 0 |
| W/PLAY | prod_beats_add | 24 | 5 | 171 | 0 |
| W/PRIDE | prod_about_as_well | 39 | 5 | 156 | 0 |
| W/PRIDE | prod_beats_add | 7 | 6 | 187 | 0 |
| W/SADNESS | prod_about_as_well | 37 | 1 | 162 | 0 |
| W/SADNESS | prod_beats_add | 8 | 8 | 184 | 0 |
| W/SEEKING | prod_beats_add | 4 | 6 | 190 | 0 |
| agreed/DISGUST | prod_about_as_well | 83 | 0 | 117 | 0 |
| agreed/FEAR | free_beats_prod | 12 | 6 | 182 | 0 |
| agreed/LUST | prod_about_as_well | 23 | 2 | 175 | 0 |
| agreed/PLAY | prod_about_as_well | 13 | 5 | 182 | 0 |
| agreed/PRIDE | prod_about_as_well | 69 | 1 | 130 | 0 |
| agreed/RAGE | prod_about_as_well | 57 | 1 | 142 | 0 |
| agreed/SEEKING | prod_about_as_well | 17 | 1 | 182 | 0 |
| agreed/SEEKING | prod_beats_add | 11 | 8 | 181 | 0 |

**4. Verdict.** **shuffle control.** The same 200 source-specific shuffles apply to all readers and channels. Exchange whole writer outcome blocks between writers with the same number of rows, preserve row order within each writer, and refit every model. The comparison limits, 2,000 writer resamples and original margin stay fixed.

**5. Limit.** A shuffle breaks the tie to the criterion and keeps everything else, so it says how often the form says met by itself and nothing about why a real met arose. Writers without another block of their size retain their outcomes.

**6. Withholding and release.** Individual records, texts, identities and fitted personal weights stay with the source. All available group statistics are reportable under DC.

**7. Tables and code.** [TP132-tags-stories.json](../../../docs/exchange/r40/block-39/results/TP132-tags-stories.json) · [w39_leg40.py](../../../scripts/w39_leg40.py) · [w39_leg40_matrix_shuffles.py](../../../scripts/w39_leg40_matrix_shuffles.py) · [Report builder](../../../scripts/r48_reports.py)
