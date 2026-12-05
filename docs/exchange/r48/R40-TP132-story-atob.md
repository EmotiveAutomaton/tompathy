# R40-TP132-story-atob · How often do shuffled story comparisons pass from half A to half B?

**1. Question and prediction.** How often do shuffled story comparisons pass from half A to half B? Refit each eligible comparison after 200 independent within-source permutations of the criterion.

**2. Source and size.** Class P. Recalled Hippocorpus stories (held release, no licence stated). Both directions reuse the same 200 pairs of within-half shuffles. 17 original successful comparisons. Each has 200 shuffled fits.

**3. Registered quantities.**

| Reader/channel | Comparison | Met | Missed | Undecided | Void |
| --- | --- | --- | --- | --- | --- |
| B/CARE | prod_about_as_well | 40 | 4 | 156 | 0 |
| B/CARE | prod_beats_add | 4 | 19 | 177 | 0 |
| B/SADNESS | prod_about_as_well | 22 | 4 | 174 | 0 |
| W/CARE | prod_about_as_well | 36 | 4 | 160 | 0 |
| W/DISGUST | prod_about_as_well | 23 | 1 | 176 | 0 |
| W/FEAR | prod_about_as_well | 25 | 1 | 174 | 0 |
| W/LUST | prod_about_as_well | 42 | 1 | 157 | 0 |
| W/PLAY | prod_about_as_well | 22 | 0 | 178 | 0 |
| W/PRIDE | prod_about_as_well | 19 | 3 | 178 | 0 |
| W/RAGE | prod_about_as_well | 28 | 2 | 170 | 0 |
| W/RAGE | prod_beats_add | 5 | 11 | 184 | 0 |
| W/SEEKING | prod_about_as_well | 22 | 1 | 177 | 0 |
| agreed/CARE | prod_about_as_well | 20 | 1 | 179 | 0 |
| agreed/DISGUST | prod_about_as_well | 18 | 2 | 180 | 0 |
| agreed/PRIDE | prod_about_as_well | 22 | 2 | 176 | 0 |
| agreed/RAGE | prod_about_as_well | 25 | 4 | 171 | 0 |
| agreed/SADNESS | prod_about_as_well | 12 | 2 | 186 | 0 |

**4. Verdict.** **shuffle control.** The same 200 source-specific shuffles apply to all readers and channels. Exchange whole writer outcome blocks between writers with the same number of rows, preserve row order within each writer, and refit every model. The comparison limits, 2,000 writer resamples and original margin stay fixed.

**5. Limit.** A shuffle breaks the tie to the criterion and keeps everything else, so it says how often the form says met by itself and nothing about why a real met arose. Writers without another block of their size retain their outcomes.

**6. Withholding and release.** Individual records, texts, identities and fitted personal weights stay with the source. All available group statistics are reportable under DC.

**7. Tables and code.** [TP132-story-atob.json](../../../docs/exchange/r40/block-34/results/TP132-story-atob.json) · [w39_leg40.py](../../../scripts/w39_leg40.py) · [w39_leg40_story_controls.py](../../../scripts/w39_leg40_story_controls.py) · [w39_leg40_matrix_shuffles.py](../../../scripts/w39_leg40_matrix_shuffles.py) · [Report builder](../../../scripts/r48_reports.py)
