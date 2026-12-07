# R41-TP156-TP129-partner · Which readings predict the liking a partner reports better than turn length?

**1. Question and prediction.** Which readings predict the liking a partner reports better than turn length? Reproduce each original correlation, then compare forecasts for held-out dialogues after adjusting for the rater’s points.

**2. Source and size.** Class P. CaSiNo negotiations, Chawla et al. (2021), CC BY 4.0. 1,030 dialogues, 2,060 participant roles and 11,919 ordinary turns.

**3. Registered quantities.**

| Reading | Original correlation | Forecast correlation | Length correlation | Difference | Paired 95% lower | Paired 95% upper |
| --- | --- | --- | --- | --- | --- | --- |
| SEEKING | 0.1253566 | 0.1252204 | 0.01691827 | 0.1083021 | 0.05037968 | 0.1642728 |
| PLAY | 0.163368 | 0.1574351 | 0.01691827 | 0.1405169 | 0.09061032 | 0.1939578 |
| LUST | 0.009793333 | -0.04738059 | 0.01691827 | -0.06429886 | -0.1252349 | -0.004414262 |
| CARE | 0.08498171 | 0.08358315 | 0.01691827 | 0.06666487 | 0.01424738 | 0.118539 |
| SADNESS | -0.08899037 | 0.09365231 | 0.01691827 | 0.07673404 | 0.01710283 | 0.1357773 |
| RAGE | -0.1200632 | 0.1192705 | 0.01691827 | 0.1023522 | 0.03221344 | 0.1743927 |
| FEAR | -0.1007015 | 0.06413159 | 0.01691827 | 0.04721332 | -0.018702 | 0.115933 |
| DISGUST | -0.06783814 | 0.06106428 | 0.01691827 | 0.044146 | -0.02180252 | 0.1089526 |
| SHAME | -0.1187933 | 0.08662297 | 0.01691827 | 0.06970469 | 0.01932103 | 0.1207962 |
| PRIDE | 0.01649263 | -0.001476373 | 0.01691827 | -0.01839465 | -0.08089493 | 0.04146038 |
| Competence | 0.08462072 | 0.08630044 | 0.01691827 | 0.06938217 | 0.01177041 | 0.129137 |
| Meaning | -0.05878004 | 0.05390576 | 0.01691827 | 0.03698749 | -0.03244586 | 0.1095958 |
| Belonging | -0.0218486 | 0.01348135 | 0.01691827 | -0.003436921 | -0.07206266 | 0.05659148 |
| Respect | 0.002238297 | -0.0300283 | 0.01691827 | -0.04694657 | -0.1078493 | 0.0144781 |
| Compassion | 0.05622508 | 0.05211006 | 0.01691827 | 0.03519178 | -0.02068101 | 0.089399 |
| Body | 0.0006350253 | -0.02975417 | 0.01691827 | -0.04667245 | -0.117491 | 0.02405948 |

**4. Verdict.** **descriptive baseline control.** Of 16 paired intervals, 7 favoured the reading, 1 favoured length and 8 included zero.

**5. Limit.** TP129 reported associations without prediction folds. Both forecasts here use identical dialogue-held-out folds and a training-only points adjustment. Mean log turn length is available; paired B valence is unavailable. Unique speakers across dialogues are unknown. TP129-partner reported the univariate adjusted associations.

**6. Withholding and release.** Individual records, texts, identities and fitted personal weights stay with the source. All available group statistics are reportable under DC.

**7. Tables and code.** [TP156-TP129-partner.json](../../../docs/exchange/r41/block-55/results/TP156-TP129-partner.json) · [w39_week41_plain.py](../../../scripts/w39_week41_plain.py) · [Report builder](../../../scripts/r48_reports.py)
