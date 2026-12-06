# R41-TP156-TP141-events · Do event readings predict writer ratings better than length and valence?

**1. Question and prediction.** Do event readings predict writer ratings better than length and valence? Keep the original five writer folds and compare each reading with the two plain features on paired writer resamples.

**2. Source and size.** Class P. Crowd-enVENT event reports and original writer ratings. 6,600 events, 2,379 writers, 6,600 valid event valence readings and 2,000 whole-writer resamples.

**3. Registered quantities.**

| Target | Reading | Reading skill | Plain skill | Gain | 95% lower | 95% upper |
| --- | --- | --- | --- | --- | --- | --- |
| Openness | topics | 0.01254439 | 0.05624941 | -0.04370502 | -0.09475325 | 0.006633688 |
| Openness | extra | -0.02677599 | 0.05624941 | -0.0830254 | -0.1381457 | -0.02790348 |
| Openness | both | -0.02962208 | 0.05624941 | -0.08587149 | -0.1383533 | -0.03480898 |
| Extraversion | topics | -0.01114351 | -0.047981 | 0.0368375 | -0.01675197 | 0.09353686 |
| Extraversion | extra | 0.02121429 | -0.047981 | 0.0691953 | 0.01262158 | 0.1241999 |
| Extraversion | both | 0.01565413 | -0.047981 | 0.06363513 | 0.008389729 | 0.1185173 |
| Agreeableness | topics | 0.05361549 | 0.01503888 | 0.03857661 | -0.01862862 | 0.09313582 |
| Agreeableness | extra | 0.04028819 | 0.01503888 | 0.02524932 | -0.02478028 | 0.07844378 |
| Agreeableness | both | 0.05316693 | 0.01503888 | 0.03812806 | -0.01632731 | 0.09217102 |
| Conscientiousness | topics | -0.0091856 | -0.01242299 | 0.003237389 | -0.0530587 | 0.05725522 |
| Conscientiousness | extra | 0.02407006 | -0.01242299 | 0.03649305 | -0.01912508 | 0.09249947 |
| Conscientiousness | both | 0.01981187 | -0.01242299 | 0.03223486 | -0.02460626 | 0.0858221 |
| Neuroticism | topics | -0.01194452 | 0.003285099 | -0.01522962 | -0.07033959 | 0.03663157 |
| Neuroticism | extra | 0.03851054 | 0.003285099 | 0.03522545 | -0.02201676 | 0.08757275 |
| Neuroticism | both | 0.02296899 | 0.003285099 | 0.01968389 | -0.03916468 | 0.07339869 |
| suddenness | topics | 0.1113835 | 0.2890366 | -0.1776532 | -0.2360483 | -0.1243323 |
| suddenness | extra | 0.2911418 | 0.2890366 | 0.002105196 | -0.04954404 | 0.05069701 |
| suddenness | both | 0.2844808 | 0.2890366 | -0.004555833 | -0.05547266 | 0.04417517 |
| familiarity | topics | 0.1872093 | 0.05427639 | 0.1329329 | 0.07700543 | 0.1919166 |
| familiarity | extra | 0.2930053 | 0.05427639 | 0.2387289 | 0.1825024 | 0.2942494 |
| familiarity | both | 0.3128431 | 0.05427639 | 0.2585667 | 0.201989 | 0.3120963 |
| predict_event | topics | 0.1475809 | 0.1175769 | 0.03000399 | -0.02382087 | 0.08412705 |
| predict_event | extra | 0.266514 | 0.1175769 | 0.1489371 | 0.09953065 | 0.1981019 |
| predict_event | both | 0.2599328 | 0.1175769 | 0.1423559 | 0.09121757 | 0.1916207 |
| pleasantness | topics | 0.1436306 | 0.7697501 | -0.6261195 | -0.6712456 | -0.5784498 |
| pleasantness | extra | 0.4542481 | 0.7697501 | -0.3155021 | -0.3523089 | -0.2767316 |
| pleasantness | both | 0.4614202 | 0.7697501 | -0.3083299 | -0.3454836 | -0.2689758 |
| unpleasantness | topics | 0.1526714 | 0.7218129 | -0.5691415 | -0.6146097 | -0.5202138 |
| unpleasantness | extra | 0.4294098 | 0.7218129 | -0.2924031 | -0.3318453 | -0.2519321 |
| unpleasantness | both | 0.4319147 | 0.7218129 | -0.2898982 | -0.3292984 | -0.2484203 |
| goal_relevance | topics | 0.2703637 | 0.08308689 | 0.1872768 | 0.1273907 | 0.2432504 |
| goal_relevance | extra | 0.3102426 | 0.08308689 | 0.2271557 | 0.1735411 | 0.2795823 |
| goal_relevance | both | 0.3359331 | 0.08308689 | 0.2528462 | 0.1961445 | 0.3050882 |
| chance_responsblt | topics | 0.2007151 | 0.1022956 | 0.09841948 | 0.04346013 | 0.1551239 |
| chance_responsblt | extra | 0.241005 | 0.1022956 | 0.1387094 | 0.08721671 | 0.190056 |
| chance_responsblt | both | 0.2368837 | 0.1022956 | 0.1345881 | 0.08201709 | 0.1871892 |
| self_responsblt | topics | 0.2229483 | 0.3732172 | -0.1502689 | -0.2037292 | -0.09649744 |
| self_responsblt | extra | 0.3852231 | 0.3732172 | 0.01200591 | -0.03458023 | 0.06057791 |
| self_responsblt | both | 0.3830488 | 0.3732172 | 0.009831644 | -0.03577425 | 0.05608921 |
| other_responsblt | topics | 0.2590601 | 0.1223326 | 0.1367274 | 0.07769871 | 0.195701 |
| other_responsblt | extra | 0.3364919 | 0.1223326 | 0.2141593 | 0.1587031 | 0.2672404 |
| other_responsblt | both | 0.3582212 | 0.1223326 | 0.2358886 | 0.1800839 | 0.2906136 |
| predict_conseq | topics | 0.06086381 | 0.1234349 | -0.06257111 | -0.1202055 | -0.007027803 |
| predict_conseq | extra | 0.126005 | 0.1234349 | 0.002570069 | -0.04684608 | 0.05269451 |
| predict_conseq | both | 0.1141526 | 0.1234349 | -0.009282351 | -0.05869383 | 0.03938669 |
| goal_support | topics | 0.1933954 | 0.5983297 | -0.4049343 | -0.4562438 | -0.3529269 |
| goal_support | extra | 0.3997454 | 0.5983297 | -0.1985843 | -0.2397683 | -0.1563432 |
| goal_support | both | 0.4042038 | 0.5983297 | -0.1941259 | -0.2369551 | -0.1510543 |
| urgency | topics | 0.107255 | 0.05914704 | 0.04810798 | -0.013186 | 0.1020277 |
| urgency | extra | 0.1666473 | 0.05914704 | 0.1075003 | 0.05469814 | 0.1633868 |
| urgency | both | 0.1717029 | 0.05914704 | 0.1125558 | 0.05619176 | 0.167746 |
| self_control | topics | 0.1414325 | 0.2450904 | -0.1036579 | -0.1578109 | -0.04691889 |
| self_control | extra | 0.2478083 | 0.2450904 | 0.002717973 | -0.0500093 | 0.05610488 |
| self_control | both | 0.2611318 | 0.2450904 | 0.01604145 | -0.03557483 | 0.06762246 |
| other_control | topics | 0.2136345 | 0.05353423 | 0.1601002 | 0.1024188 | 0.2176653 |
| other_control | extra | 0.2220422 | 0.05353423 | 0.168508 | 0.1107977 | 0.2252521 |
| other_control | both | 0.2499183 | 0.05353423 | 0.196384 | 0.1408119 | 0.2515211 |
| chance_control | topics | 0.1970705 | 0.09894143 | 0.09812912 | 0.03945779 | 0.1513982 |
| chance_control | extra | 0.2095349 | 0.09894143 | 0.1105935 | 0.05153778 | 0.1647472 |
| chance_control | both | 0.231768 | 0.09894143 | 0.1328266 | 0.07671411 | 0.1856862 |
| accept_conseq | topics | 0.05400322 | 0.1594692 | -0.105466 | -0.1611576 | -0.04924343 |
| accept_conseq | extra | 0.1598595 | 0.1594692 | 0.000390331 | -0.05100379 | 0.05432536 |
| accept_conseq | both | 0.1551392 | 0.1594692 | -0.004329962 | -0.05716912 | 0.04958406 |
| standards | topics | 0.1193191 | 0.5388647 | -0.4195456 | -0.4714904 | -0.3704022 |
| standards | extra | 0.322073 | 0.5388647 | -0.2167917 | -0.2594751 | -0.1744318 |
| standards | both | 0.3315523 | 0.5388647 | -0.2073124 | -0.2482614 | -0.1626584 |
| social_norms | topics | 0.1204215 | 0.3975449 | -0.2771235 | -0.3299612 | -0.2268506 |
| social_norms | extra | 0.3409549 | 0.3975449 | -0.05659009 | -0.09835867 | -0.01543933 |
| social_norms | both | 0.3451514 | 0.3975449 | -0.05239356 | -0.09527845 | -0.01111113 |
| attention | topics | 0.04527738 | -0.02621599 | 0.07149337 | 0.01540506 | 0.1282642 |
| attention | extra | 0.1674249 | -0.02621599 | 0.1936409 | 0.1383125 | 0.2505817 |
| attention | both | 0.1456676 | -0.02621599 | 0.1718836 | 0.1158428 | 0.2290911 |
| not_consider | topics | 0.0809367 | 0.504295 | -0.4233583 | -0.4757146 | -0.3668634 |
| not_consider | extra | 0.2570328 | 0.504295 | -0.2472622 | -0.2906489 | -0.2040904 |
| not_consider | both | 0.2678795 | 0.504295 | -0.2364156 | -0.2796935 | -0.1931182 |
| effort | topics | 0.1142261 | 0.2210206 | -0.1067944 | -0.1635592 | -0.05282709 |
| effort | extra | 0.2518566 | 0.2210206 | 0.03083602 | -0.02152932 | 0.08453818 |
| effort | both | 0.2452252 | 0.2210206 | 0.02420461 | -0.02797159 | 0.07903065 |
| intensity | topics | 0.1709265 | 0.06258615 | 0.1083404 | 0.05043868 | 0.165923 |
| intensity | extra | 0.2802307 | 0.06258615 | 0.2176446 | 0.1647594 | 0.2698972 |
| intensity | both | 0.2825843 | 0.06258615 | 0.2199981 | 0.1635008 | 0.2733368 |

**4. Verdict.** **descriptive.** Of 81 intervals, 30 favoured the topic or tag reading, 26 favoured plain features, and 25 included zero.

**5. Limit.** Writer means of log words per event and available reader-B pleasantness minus unpleasantness, using the parent training folds. One source and a mixed-length roster. The parent had no registered primary topic count. These estimates are descriptive. Parent TP141-events gives the original topic and tag skills and source calibration.

**6. Withholding and release.** Individual records, texts, identities and fitted personal weights stay with the source. All available group statistics are reportable under DC.

**7. Tables and code.** [TP156-TP141-events.json](../../../docs/exchange/r41/block-41/results/TP156-TP141-events.json) · [w39_week41_plain.py](../../../scripts/w39_week41_plain.py) · [Report builder](../../../scripts/r48_reports.py)
