# R42-TP168-coso-prompts · Does one writing prompt drive the social comparisons?

**1. Question and prediction.** Does one writing prompt drive the social comparisons? Use one prompt at a time and each pair of prompts on common writers. Compare the frozen social score against log word count and W tone, B tone and the paired mean. Keep five writer folds, 2,000 writer draws and 200 shuffles. Flag negative leads after an omission.

**2. Source and size.** Class P. CoSoWELL release 2. The text column counts available narratives before survey exclusions. 8,832 personal narratives. For each outcome all six prompt subsets and three control choices share a common writer set.

**3. Registered quantities.**

| Control | Outcome | Prompts | Texts | Writers | Excluded | Lead | Lower 95% | Upper 95% | Adds | Lower 95% | Upper 95% | Lead / 200 | Adds / 200 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| B | contact | future | 2944 | 1243 | 18 | 0.08858336 | 0.01604169 | 0.1606464 | 0.08771216 | 0.03575691 | 0.1399932 | 0 | 0 |
| B | contact | past | 2944 | 1243 | 18 | 0 | -0.03773404 | 0.02030335 | 0 | -0.005320742 | 0.01411163 | 1 | 0 |
| B | contact | without-future | 5888 | 1243 | 18 | 0.07131494 | 0.003800668 | 0.1244618 | 0.03359957 | 0 | 0.07851046 | 2 | 1 |
| B | contact | without-past | 5888 | 1243 | 18 | 0.1131122 | 0.03993457 | 0.1795449 | 0.1046661 | 0.04829782 | 0.1580501 | 0 | 1 |
| B | contact | without-yesterday | 5888 | 1243 | 18 | 0.09661124 | 0.02435224 | 0.1638961 | 0.09004968 | 0.03531534 | 0.1412069 | 0 | 2 |
| B | contact | yesterday | 2944 | 1243 | 18 | 0.08952171 | 0.02158232 | 0.1413047 | 0.07070097 | 0.01003717 | 0.1169431 | 2 | 2 |
| B | network | future | 2944 | 1241 | 18 | 0.1337612 | 0.05791339 | 0.1908376 | 0.126365 | 0.05748943 | 0.1811974 | 0 | 0 |
| B | network | past | 2944 | 1241 | 18 | 0 | -0.001131941 | 0.03502304 | 0 | 0 | 0.008283537 | 1 | 0 |
| B | network | without-future | 5888 | 1241 | 18 | 0.08474517 | 0.02882156 | 0.1384621 | 0.06490101 | 0.008930211 | 0.1191509 | 1 | 0 |
| B | network | without-past | 5888 | 1241 | 18 | 0.1636302 | 0.0934311 | 0.2166525 | 0.1528478 | 0.08169931 | 0.2056011 | 0 | 0 |
| B | network | without-yesterday | 5888 | 1241 | 18 | 0.1178589 | 0.04483912 | 0.1712579 | 0.1040246 | 0.03876055 | 0.1525595 | 0 | 1 |
| B | network | yesterday | 2944 | 1241 | 18 | 0.117623 | 0.05961407 | 0.1735872 | 0.1022561 | 0.04478712 | 0.1587844 | 2 | 0 |
| W | contact | future | 2944 | 1243 | 18 | 0.08607117 | 0.01331909 | 0.1574053 | 0.08687281 | 0.0368227 | 0.1379586 | 0 | 0 |
| W | contact | past | 2944 | 1243 | 18 | 0 | -0.03078827 | 0.02187327 | 0 | -0.002550354 | 0.01570945 | 2 | 0 |
| W | contact | without-future | 5888 | 1243 | 18 | 0.07131494 | 0.008584258 | 0.1257108 | 0.03077055 | 0 | 0.08087821 | 2 | 1 |
| W | contact | without-past | 5888 | 1243 | 18 | 0.1187324 | 0.04895421 | 0.1844489 | 0.109251 | 0.05448566 | 0.1606955 | 0 | 1 |
| W | contact | without-yesterday | 5888 | 1243 | 18 | 0.1006132 | 0.02574433 | 0.1656874 | 0.09104142 | 0.03434778 | 0.1422238 | 0 | 1 |
| W | contact | yesterday | 2944 | 1243 | 18 | 0.08952171 | 0.02293968 | 0.1415713 | 0.06970972 | 0.01044011 | 0.1168661 | 2 | 1 |
| W | network | future | 2944 | 1241 | 18 | 0.1311745 | 0.05660519 | 0.1885352 | 0.1262355 | 0.05704602 | 0.1806385 | 0 | 0 |
| W | network | past | 2944 | 1241 | 18 | 0 | 0 | 0.03501683 | 0 | 0 | 0.00776022 | 1 | 0 |
| W | network | without-future | 5888 | 1241 | 18 | 0.08474517 | 0.0287777 | 0.1378849 | 0.06428232 | 0.009234864 | 0.1183324 | 1 | 0 |
| W | network | without-past | 5888 | 1241 | 18 | 0.161857 | 0.09355611 | 0.2149532 | 0.1544459 | 0.08668557 | 0.2079324 | 0 | 0 |
| W | network | without-yesterday | 5888 | 1241 | 18 | 0.1155375 | 0.04330562 | 0.1693885 | 0.1044734 | 0.03867308 | 0.1540686 | 0 | 1 |
| W | network | yesterday | 2944 | 1241 | 18 | 0.117623 | 0.05961407 | 0.1735872 | 0.1060745 | 0.04780898 | 0.1631904 | 2 | 0 |
| mean | contact | future | 2944 | 1243 | 18 | 0.0870682 | 0.01580889 | 0.1603692 | 0.08721344 | 0.03706855 | 0.1389832 | 0 | 0 |
| mean | contact | past | 2944 | 1243 | 18 | 0 | -0.032931 | 0.02105337 | 0 | -0.004404929 | 0.01435101 | 2 | 0 |
| mean | contact | without-future | 5888 | 1243 | 18 | 0.07131494 | 0.005996241 | 0.1255174 | 0.03140028 | 0 | 0.07984019 | 2 | 1 |
| mean | contact | without-past | 5888 | 1243 | 18 | 0.1156213 | 0.04341609 | 0.1823634 | 0.1065208 | 0.05128388 | 0.1581905 | 0 | 1 |
| mean | contact | without-yesterday | 5888 | 1243 | 18 | 0.09815444 | 0.02524904 | 0.164572 | 0.08990757 | 0.03430094 | 0.1413728 | 0 | 2 |
| mean | contact | yesterday | 2944 | 1243 | 18 | 0.08952171 | 0.02198711 | 0.1413665 | 0.07012212 | 0.01013479 | 0.1162016 | 2 | 2 |
| mean | network | future | 2944 | 1241 | 18 | 0.1302935 | 0.05583876 | 0.1884413 | 0.1242876 | 0.05558116 | 0.1786967 | 0 | 0 |
| mean | network | past | 2944 | 1241 | 18 | 0 | 0 | 0.03502304 | 0 | 0 | 0.005369996 | 1 | 0 |
| mean | network | without-future | 5888 | 1241 | 18 | 0.08474517 | 0.02882156 | 0.1384621 | 0.06401332 | 0.008698732 | 0.1183698 | 1 | 0 |
| mean | network | without-past | 5888 | 1241 | 18 | 0.1619821 | 0.09293265 | 0.2159146 | 0.1527406 | 0.08353746 | 0.2063505 | 0 | 0 |
| mean | network | without-yesterday | 5888 | 1241 | 18 | 0.116716 | 0.04476001 | 0.1698531 | 0.1045262 | 0.03973648 | 0.1533684 | 0 | 1 |
| mean | network | yesterday | 2944 | 1241 | 18 | 0.117623 | 0.05961407 | 0.1735872 | 0.1042905 | 0.04656682 | 0.1609349 | 2 | 0 |

**4. Verdict.** **exploratory.** Across the 18 prompt omissions, 0 ordinary leads reversed sign and 18 had intervals entirely above zero. The omission estimates ranged from 0.07131 to 0.16363.

**5. Limit.** Estimates share writers and overlap in text. There is no calibration for these subsets. Ordinary leads do not replace any registered decision. Both full comparisons were positive. Network size retained its lead in both writer halves and contact in one.

**6. Withholding and release.** Individual records, texts, identities and fitted personal weights stay with the source. All available group statistics are reportable under DC.

**7. Tables and code.** [TP168-coso-prompts.json](../../../docs/exchange/r42/block-90/results/TP168-coso-prompts.json) · [QUESTIONS.md](../../../docs/exchange/r42/block-90/QUESTIONS.md) · [R42-TP168-TP171-coso.md](../../../docs/exchange/r48/R42-TP168-TP171-coso.md) · [w39_week42_social_prompts.py](../../../scripts/w39_week42_social_prompts.py) · [Report builder](../../../scripts/r48_reports.py)
