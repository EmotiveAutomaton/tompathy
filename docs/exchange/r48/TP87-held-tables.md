# TP87-held-tables · Which groups of tags recur after holding topics constant?

**1. Question and prediction.** Which groups of tags recur after holding topics constant? The analyst predicted a positive map margin over the upper rotated band.

**2. Source and size.** Class P. Blog Authorship Corpus. TP80’s unplanted, 100-topic held-author outputs and the TP70 opening-length adjustment. 5,426 authors, 372,842 opening occurrences. The grouping comparison used 100 paired author draws and 1,000 sets in each control family. Channel associations used 2,000 author draws.

**3. Registered quantities.**

| Panel | Grouping | Controls | Statistic | Author interval | Control band | Percentile | Upper-band margin | Margin interval | Orientation p |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| full | map | rot | 0.2472073 | [0.2388689, 0.2563553] | [0.06372385, 0.1701081] | 100 | 0.07709926 | [0.0688648, 0.08702752] | 0.000999001 |
| full | map | iso | 0.2472073 | [0.2388689, 0.2563553] | [-0.04360766, 0.05358594] | 100 | 0.1936214 | [0.1835173, 0.2012804] | 0.000999001 |
| full | meaning | rot | 0.09748146 | [0.08130423, 0.1137564] | [-0.01688351, 0.2314091] | 49.8 | -0.1339277 | [-0.1544428, -0.1173876] | 0.5024975 |
| full | meaning | iso | 0.09748146 | [0.08130423, 0.1137564] | [-0.1145026, 0.1285119] | 93.9 | -0.03103043 | [-0.04785848, -0.01346825] | 0.06193806 |
| full | print | rot | 0.2855492 | [0.2765306, 0.2950881] | [0.0951706, 0.2197639] | 99.9 | 0.06578531 | [0.05572603, 0.07638991] | 0.001998002 |
| full | print | iso | 0.2855492 | [0.2765306, 0.2950881] | [-0.04834529, 0.05534235] | 100 | 0.2302068 | [0.2198051, 0.2407127] | 0.000999001 |
| full | thread | rot | 0.2555321 | [0.2444305, 0.2665983] | [0.0803058, 0.2299622] | 99.6 | 0.02556989 | [0.01406894, 0.03679088] | 0.004995005 |
| full | thread | iso | 0.2555321 | [0.2444305, 0.2665983] | [-0.0517478, 0.06499825] | 100 | 0.1905339 | [0.1789604, 0.2014444] | 0.000999001 |
| firstRemoved | map | rot | 0.02131886 | [0.01057864, 0.03349489] | [-0.06216942, 0.1127701] | 58.7 | -0.0914512 | [-0.1023362, -0.08013971] | 0.4135864 |
| firstRemoved | map | iso | 0.02131886 | [0.01057864, 0.03349489] | [-0.04617165, 0.04513438] | 81 | -0.02381553 | [-0.0354916, -0.01339983] | 0.1908092 |
| firstRemoved | meaning | rot | 0.03410908 | [0.01657621, 0.05442418] | [-0.04777145, 0.2094717] | 19.4 | -0.1753626 | [-0.196653, -0.1546208] | 0.8061938 |
| firstRemoved | meaning | iso | 0.03410908 | [0.01657621, 0.05442418] | [-0.1233093, 0.1240969] | 71.2 | -0.08998783 | [-0.1124005, -0.07069731] | 0.2887113 |
| firstRemoved | print | rot | 0.0355837 | [0.02368594, 0.05364212] | [-0.07319961, 0.1470317] | 61.2 | -0.111448 | [-0.1226633, -0.09251281] | 0.3886114 |
| firstRemoved | print | iso | 0.0355837 | [0.02368594, 0.05364212] | [-0.04950478, 0.04813081] | 91.1 | -0.01254711 | [-0.02599227, 0.003833834] | 0.08991009 |
| firstRemoved | thread | rot | 0.03062615 | [0.007453314, 0.06166426] | [-0.1120554, 0.1628293] | 65.7 | -0.1322032 | [-0.1562032, -0.09760026] | 0.3436563 |
| firstRemoved | thread | iso | 0.03062615 | [0.007453314, 0.06166426] | [-0.05606302, 0.05823274] | 85.2 | -0.0276066 | [-0.05206657, 0.003579634] | 0.1488511 |

| Panel | Difference of standardized excess | Difference | Author interval | Orientation p |
| --- | --- | --- | --- | --- |
| full | printMinusMap | -0.2094005 | [-0.2858241, -0.1295822] | 0.8081918 |
| full | printMinusThread | 0.3396296 | [0.2807742, 0.3963967] | 0.006993007 |
| full | threadMinusMap | -0.5490301 | [-0.6292124, -0.4622065] | 0.978022 |
| firstRemoved | printMinusMap | 0.02779841 | [-0.01089171, 0.07541137] | 0.4435564 |
| firstRemoved | printMinusThread | -0.02479394 | [-0.08747103, 0.04035736] | 0.6073926 |
| firstRemoved | threadMinusMap | 0.05259235 | [-0.002999509, 0.1200987] | 0.4205794 |

| Panel | Control | Component floor | Resampled interval |
| --- | --- | --- | --- |
| full | iso | 4 | [4, 5] |
| full | rot | 3 | [0, 4] |
| firstRemoved | iso | 5 | [3, 5] |
| firstRemoved | rot | 3 | [2, 3] |

| Dimension | Anchor | Half-to-half congruence | Eligible | Signed loadings of at least 0.40 in magnitude |
| --- | --- | --- | --- | --- |
| 2 | order | 0.9598839 | yes | contact (-0.491), order (+0.745), curiosity (-0.465), tranquility (+0.531), savings (+0.494), health (+0.508), acceptance (-0.472) |
| 2 | status | 0.9869961 | yes | status (+0.741), approval (+0.618), competition (+0.736), power (+0.641), honor (+0.453) |
| 3 | contact | 0.9852486 | yes | contact (+0.739), romance (+0.518), acceptance (+0.565) |
| 3 | order | 0.9904108 | yes | order (+0.685), curiosity (-0.614), tranquility (+0.544), health (+0.646) |
| 3 | status | 0.9971998 | yes | status (+0.747), approval (+0.659), competition (+0.716), power (+0.647), honor (+0.509) |
| 4 | contact | 0.9895764 | yes | contact (+0.729), family (+0.421), savings (-0.402), romance (+0.514), acceptance (+0.553) |
| 4 | curiosity | 0.988937 | yes | curiosity (+0.728), indep (+0.712), serenity (+0.475) |
| 4 | status | 0.9961992 | yes | status (+0.750), approval (+0.681), competition (+0.724), power (+0.648), honor (+0.504) |
| 4 | tranquility | 0.9901305 | yes | order (+0.680), tranquility (+0.722), health (+0.685) |

| Linear channel | Comparison | Anchor or group | Spearman r | Highest | Share of wins |
| --- | --- | --- | --- | --- | --- |
| CARE | components | contact | 0.2470303 | yes | 1 |
| CARE | components | order | 0.04241979 | no | 0 |
| CARE | components | status | -0.0817397 | no | 0 |
| CARE | mapGroups | N1 | 0.004217263 | no | 0 |
| CARE | mapGroups | N2 | -0.06712257 | no | 0 |
| CARE | mapGroups | N3 | 0.2037823 | yes | 1 |
| CARE | mapGroups | N4 | -0.04120837 | no | 0 |
| CARE | mapGroups | N5 | -0.0567117 | no | 0 |
| CARE | mapGroups | N6 | 0.127412 | no | 0 |
| DISGUST | components | contact | -0.1195763 | no | 0 |
| DISGUST | components | order | 0.1706703 | yes | 1 |
| DISGUST | components | status | 0.01960786 | no | 0 |
| DISGUST | mapGroups | N1 | -0.1382785 | no | 0 |
| DISGUST | mapGroups | N2 | -0.04259996 | no | 0 |
| DISGUST | mapGroups | N3 | -0.1984387 | no | 0 |
| DISGUST | mapGroups | N4 | 0.02780253 | no | 0 |
| DISGUST | mapGroups | N5 | -0.1522125 | no | 0 |
| DISGUST | mapGroups | N6 | 0.2095813 | yes | 1 |
| FEAR | components | contact | -0.2727873 | no | 0 |
| FEAR | components | order | 0.09800393 | yes | 1 |
| FEAR | components | status | -0.06337507 | no | 0 |
| FEAR | mapGroups | N1 | 0.004806224 | no | 0 |
| FEAR | mapGroups | N2 | 0.1307129 | yes | 0.699 |
| FEAR | mapGroups | N3 | -0.1881412 | no | 0 |
| FEAR | mapGroups | N4 | -0.09897367 | no | 0 |
| FEAR | mapGroups | N5 | 0.1079745 | no | 0.0835 |
| FEAR | mapGroups | N6 | 0.1193506 | no | 0.2175 |
| LUST | components | contact | 0.08752728 | yes | 0.9995 |
| LUST | components | order | 0.02243575 | no | 0.0005 |
| LUST | components | status | -0.01678044 | no | 0 |
| LUST | mapGroups | N1 | 0.1008251 | yes | 0.658 |
| LUST | mapGroups | N2 | 0.01933276 | no | 0 |
| LUST | mapGroups | N3 | 0.0527451 | no | 0.0015 |
| LUST | mapGroups | N4 | 0.03669858 | no | 0.0005 |
| LUST | mapGroups | N5 | -0.07594033 | no | 0 |
| LUST | mapGroups | N6 | 0.09175434 | no | 0.34 |
| PLAY | components | contact | 0.3411567 | yes | 1 |
| PLAY | components | order | -0.0191325 | no | 0 |
| PLAY | components | status | 0.01361685 | no | 0 |
| PLAY | mapGroups | N1 | 0.08410712 | no | 0 |
| PLAY | mapGroups | N2 | -0.2232531 | no | 0 |
| PLAY | mapGroups | N3 | 0.1632331 | no | 0.2995 |
| PLAY | mapGroups | N4 | 0.08515907 | no | 0 |
| PLAY | mapGroups | N5 | -0.2837665 | no | 0 |
| PLAY | mapGroups | N6 | 0.1739318 | yes | 0.7005 |
| PRIDE | components | contact | 0.04768602 | no | 0 |
| PRIDE | components | order | -0.01900438 | no | 0 |
| PRIDE | components | status | 0.2669004 | yes | 1 |
| PRIDE | mapGroups | N1 | 0.05676466 | no | 0 |
| PRIDE | mapGroups | N2 | 0.1106491 | no | 0 |
| PRIDE | mapGroups | N3 | 0.2374479 | no | 0.3335 |
| PRIDE | mapGroups | N4 | 0.2412429 | yes | 0.4425 |
| PRIDE | mapGroups | N5 | 0.2340893 | no | 0.224 |
| PRIDE | mapGroups | N6 | -0.1569722 | no | 0 |
| RAGE | components | contact | -0.02383325 | no | 0 |
| RAGE | components | order | 0.3270274 | yes | 1 |
| RAGE | components | status | 0.1252138 | no | 0 |
| RAGE | mapGroups | N1 | -0.2211332 | no | 0 |
| RAGE | mapGroups | N2 | 0.02152681 | no | 0 |
| RAGE | mapGroups | N3 | -0.102498 | no | 0 |
| RAGE | mapGroups | N4 | 0.1414404 | no | 0 |
| RAGE | mapGroups | N5 | -0.0465811 | no | 0 |
| RAGE | mapGroups | N6 | 0.3241823 | yes | 1 |
| SADNESS | components | contact | 0.1218679 | yes | 1 |
| SADNESS | components | order | 0.0315734 | no | 0 |
| SADNESS | components | status | -0.2142758 | no | 0 |
| SADNESS | mapGroups | N1 | -0.171929 | no | 0 |
| SADNESS | mapGroups | N2 | 0.01385621 | no | 0 |
| SADNESS | mapGroups | N3 | 0.0675894 | no | 0.4225 |
| SADNESS | mapGroups | N4 | -0.2163647 | no | 0 |
| SADNESS | mapGroups | N5 | 0.02934845 | no | 0.0035 |
| SADNESS | mapGroups | N6 | 0.07097616 | yes | 0.574 |
| SEEKING | components | contact | 0.03190068 | yes | 1 |
| SEEKING | components | order | -0.1308448 | no | 0 |
| SEEKING | components | status | -0.1586057 | no | 0 |
| SEEKING | mapGroups | N1 | 0.1275771 | yes | 1 |
| SEEKING | mapGroups | N2 | -0.02109487 | no | 0 |
| SEEKING | mapGroups | N3 | -0.03123712 | no | 0 |
| SEEKING | mapGroups | N4 | -0.1243191 | no | 0 |
| SEEKING | mapGroups | N5 | -0.2601076 | no | 0 |
| SEEKING | mapGroups | N6 | -0.0768585 | no | 0 |
| SHAME | components | contact | -0.02394774 | no | 0 |
| SHAME | components | order | 0.1680308 | yes | 1 |
| SHAME | components | status | 0.07218879 | no | 0 |
| SHAME | mapGroups | N1 | -0.1696836 | no | 0 |
| SHAME | mapGroups | N2 | 0.1829631 | yes | 1 |
| SHAME | mapGroups | N3 | -0.01412591 | no | 0 |
| SHAME | mapGroups | N4 | 0.0762561 | no | 0 |
| SHAME | mapGroups | N5 | 0.0390817 | no | 0 |
| SHAME | mapGroups | N6 | 0.07955953 | no | 0 |

**4. Verdict.** **above the rotated band.** The map’s margin over the upper rotated band was 0.07709926, with author interval [0.0688648, 0.08702752].

**5. Limit.**

Limit: Removing shared topics cannot remove every topic specific to one writer. Rotations and the chosen dimension affect the component labels.

**6. Withholding and release.** Aggregate groupings, loadings and correlations are reported. Author vectors and resampled records remain private.

**7. Tables and code.** [readers-tp87-held-tables-2026-11.json](../../../engine/validation/readers-tp87-held-tables-2026-11.json) · [TP87-held.md](../../../docs/exchange/result-sheets/TP87-held.md) · [day_group_held_summary.py](../../../scripts/day_group_held_summary.py) · [day_group_held_summary_check.py](../../../scripts/day_group_held_summary_check.py) · [Report builder](../../../scripts/r48_reports.py)
