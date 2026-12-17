# R42-TP197-line · How closely can one normal line reproduce the observed distribution of coping codes?

**1. Question and prediction.** How closely can one normal line reproduce the observed distribution of coping codes? Fit a place and spread per feeling, fixing anger at zero and one, and a linear log odds function per code with code 4 as reference. Search 60 starts per box. Near means within 0.05 of the best log likelihood. The boundary tolerance is 0.01.

**2. Source and size.** Class P. ISEAR, six unpleasant feelings with each respondent’s own coping response. 6,343 coded reports from 1,096 respondents. Two searches in 189.32 seconds. The count rows precede the model parameters and contributions.

**3. Registered quantities.**

| Feeling or box | Code 1 or field | Code 2 or value | Code 3 | Code 4 | Code 5 | Reports |
| --- | --- | --- | --- | --- | --- | --- |
| fear | 342 | 195 | 141 | 137 | 250 | 1065 |
| anger | 328 | 71 | 144 | 136 | 386 | 1065 |
| sadness | 506 | 58 | 106 | 202 | 208 | 1080 |
| disgust | 249 | 127 | 163 | 299 | 214 | 1052 |
| shame | 222 | 167 | 180 | 191 | 276 | 1036 |
| guilt | 200 | 185 | 163 | 151 | 346 | 1045 |
| Both searches | Seconds | 189.316 | Starts per box | 60 | Seed | 0 |
| default | Deviance | 80.69206 | Near | 7 | On boundary | 2 |
| default | a1 | 13.10146 |  |  |  |  |
| default | a2 | 0.6979521 |  |  |  |  |
| default | a3 | 0.4192842 |  |  |  |  |
| default | a5 | 13.41764 |  |  |  |  |
| default | s1 | 30 |  |  |  |  |
| default | s2 | 0.7315927 |  |  |  |  |
| default | s3 | 0.4033499 |  |  |  |  |
| default | s5 | 29.4864 |  |  |  |  |
| default | place fear | -0.2294917 |  |  |  |  |
| default | place sadness | 1.023159 |  |  |  |  |
| default | place disgust | -0.7660375 |  |  |  |  |
| default | place shame | -0.4678826 |  |  |  |  |
| default | place guilt | -0.4142325 |  |  |  |  |
| default | log spread fear | 0.1155884 |  |  |  |  |
| default | log spread sadness | 1.270375 |  |  |  |  |
| default | log spread disgust | 0.7535798 |  |  |  |  |
| default | log spread shame | -0.1693271 |  |  |  |  |
| default | log spread guilt | -1.6 |  |  |  |  |
| default | Deviance | anger | 26.62244 |  |  |  |
| default | Deviance | disgust | 1.842383 |  |  |  |
| default | Deviance | fear | 47.41979 |  |  |  |
| default | Deviance | guilt | 2.128523 |  |  |  |
| default | Deviance | sadness | 2.580615 |  |  |  |
| default | Deviance | shame | 0.098307 |  |  |  |
| wide | Deviance | 80.37184 | Near | 5 | On boundary | 2 |
| wide | a1 | 25.93976 |  |  |  |  |
| wide | a2 | 0.6179366 |  |  |  |  |
| wide | a3 | 0.3717491 |  |  |  |  |
| wide | a5 | 26.22992 |  |  |  |  |
| wide | s1 | 59.99978 |  |  |  |  |
| wide | s2 | 0.6669664 |  |  |  |  |
| wide | s3 | 0.3683561 |  |  |  |  |
| wide | s5 | 59.53544 |  |  |  |  |
| wide | place fear | -0.235731 |  |  |  |  |
| wide | place sadness | 1.112385 |  |  |  |  |
| wide | place disgust | -0.781232 |  |  |  |  |
| wide | place shame | -0.4676318 |  |  |  |  |
| wide | place guilt | -0.4211014 |  |  |  |  |
| wide | log spread fear | 0.1082733 |  |  |  |  |
| wide | log spread sadness | 1.328431 |  |  |  |  |
| wide | log spread disgust | 0.7946728 |  |  |  |  |
| wide | log spread shame | -0.2016226 |  |  |  |  |
| wide | log spread guilt | -2.3 |  |  |  |  |
| wide | Deviance | anger | 26.004 |  |  |  |
| wide | Deviance | disgust | 2.003721 |  |  |  |
| wide | Deviance | fear | 47.65905 |  |  |  |
| wide | Deviance | guilt | 2.199371 |  |  |  |
| wide | Deviance | sadness | 2.36247 |  |  |  |
| wide | Deviance | shame | 0.143227 |  |  |  |

**4. Verdict.** **description.** The default deviance was 80.6921 and the wide deviance was 80.3718. Both reproduce the analyst’s rounded figures. Two values reached each boundary. Fear and anger contributed 47.42 and 26.62 in the default box.

**5. Limit.** The best search inside each box gives an upper bound on distance from this particular normal line with linear log odds. Boundary values can move with the box. The table had already been fitted. A line with flexible shapes or curved odds remains possible. The codes describe remembered options, and prompts affect which events are recalled. Differences are also compatible with distinct needs and a single overall rating. Appraisal accounts describe differences in coping by feeling. The analyst had already fitted the six rows. This is a description with no novelty claim.

**6. Withholding and release.** Individual records, texts, identities and fitted personal weights stay with the source. All available group statistics are reportable under DC.

**7. Tables and code.** [TP197-line.json](../../../docs/exchange/r42/block-115/results/TP197-line.json) · [TOMPATHY_0.3_ENGINE_PACKET_2026-12-16.md](../../../TOMPATHY_0.3_ENGINE_PACKET_2026-12-16.md) · [tp197_line.py](../../../scripts/tp197_line.py) · [w39_week42_line16.py](../../../scripts/w39_week42_line16.py) · [R42-TP197-bind.md](../../../docs/exchange/r48/R42-TP197-bind.md) · [Report builder](../../../scripts/r48_reports.py)
