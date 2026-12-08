# R41-TP156-TP117-waves · Do the saved topic forecasts predict held-out ratings better than simple text features?

**1. Question and prediction.** Do the saved topic forecasts predict held-out ratings better than simple text features? Compare each fixed TP117 forecast with simple features on the same writers and folds.

**2. Source and size.** Class P. Real World Worry Waves. Original TP117 forecasts and held-out outcomes. 1,152 writers and 7,299 texts. Each row gives the number with the target rating. Reader B valence was available on 606 texts.

**3. Registered quantities.**

| Original fit | Outcome | Writers | Topic Spearman correlation | Plain-feature correlation | Difference | 95% lower | 95% upper |
| --- | --- | --- | --- | --- | --- | --- | --- |
| both-k16-adjusted | domviolence | 1152 | 0.02045043 | -0.07407021 | 0.09452065 | 0.01024751 | 0.1728781 |
| both-k16-adjusted | financial | 1152 | 0.1427239 | 0.06132426 | 0.0813996 | -0.003155544 | 0.162369 |
| both-k16-adjusted | gettingbasics | 1152 | 0.139107 | 0.02318343 | 0.1159236 | 0.03684888 | 0.195242 |
| both-k16-adjusted | losingjob | 1152 | 0.01505783 | 0.03617007 | -0.02111224 | -0.1007675 | 0.06031479 |
| both-k16-adjusted | mental_lovedones | 1152 | 0.09937855 | 0.04500258 | 0.05437597 | -0.02272507 | 0.129449 |
| both-k16-adjusted | mental_own | 1152 | 0.1480684 | 0.07493136 | 0.07313701 | -0.008758794 | 0.1508922 |
| both-k16-adjusted | physical_lovedones | 1152 | 0.1071845 | 0.06794053 | 0.03924397 | -0.04011936 | 0.1100732 |
| both-k16-adjusted | physical_own | 1152 | 0.1764263 | 0.06024945 | 0.1161768 | 0.03874372 | 0.1970776 |
| both-k16-adjusted | safety_lovedones | 1152 | 0.1109588 | 0.05515472 | 0.05580412 | -0.02467409 | 0.1377238 |
| both-k16-adjusted | safety_own | 1152 | 0.1382659 | 0.09359675 | 0.04466912 | -0.03203059 | 0.1290212 |
| both-k16-adjusted | separatedfamily | 1152 | 0.1017576 | 0.07549719 | 0.02626042 | -0.0507349 | 0.1040242 |
| both-k16-adjusted | socialunrest | 1152 | 0.02608793 | -0.04147092 | 0.06755885 | -0.01201133 | 0.1482751 |
| both-k16-adjusted | worry | 1152 | 0.2943736 | 0.06666834 | 0.2277053 | 0.15255 | 0.3013484 |
| both-k16-adjusted | anger | 1152 | 0.2770924 | 0.0356279 | 0.2414645 | 0.1606427 | 0.3162626 |
| both-k16-adjusted | disgust | 1152 | 0.2549281 | 0.06597338 | 0.1889547 | 0.1082342 | 0.2691668 |
| both-k16-adjusted | fear | 1152 | 0.195568 | 0.04069939 | 0.1548686 | 0.07868013 | 0.2311658 |
| both-k16-adjusted | anxiety | 1152 | 0.2029064 | 0.112308 | 0.09059843 | 0.01245949 | 0.1658792 |
| both-k16-adjusted | sadness | 1152 | 0.2042002 | 0.07654134 | 0.1276588 | 0.05116627 | 0.2016214 |
| both-k16-adjusted | happiness | 1152 | 0.08114323 | 0.04571184 | 0.03543139 | -0.03681358 | 0.1131702 |
| both-k16-adjusted | relaxation | 1152 | 0.1771859 | 0.07583885 | 0.101347 | 0.02598732 | 0.1826596 |
| both-k16-adjusted | desire | 1152 | 0.07743522 | 0.03504187 | 0.04239335 | -0.03945269 | 0.1251254 |
| both-k16-unadjusted | domviolence | 1152 | 0.06909035 | -0.07407021 | 0.1431606 | 0.06299903 | 0.2179476 |
| both-k16-unadjusted | financial | 1152 | 0.1563325 | 0.06132426 | 0.09500823 | 0.01023981 | 0.1756979 |
| both-k16-unadjusted | gettingbasics | 1152 | 0.1061365 | 0.02318343 | 0.08295302 | 0.005984875 | 0.1614996 |
| both-k16-unadjusted | losingjob | 1152 | 0.08863132 | 0.03617007 | 0.05246125 | -0.02843231 | 0.1331493 |
| both-k16-unadjusted | mental_lovedones | 1152 | 0.164982 | 0.04500258 | 0.1199795 | 0.04322107 | 0.1963557 |
| both-k16-unadjusted | mental_own | 1152 | 0.2231429 | 0.07493136 | 0.1482115 | 0.06970596 | 0.2284246 |
| both-k16-unadjusted | physical_lovedones | 1152 | 0.1791815 | 0.06794053 | 0.111241 | 0.0346126 | 0.1848358 |
| both-k16-unadjusted | physical_own | 1152 | 0.2103515 | 0.06024945 | 0.150102 | 0.07693089 | 0.2294858 |
| both-k16-unadjusted | safety_lovedones | 1152 | 0.1895846 | 0.05515472 | 0.1344299 | 0.05816636 | 0.2117454 |
| both-k16-unadjusted | safety_own | 1152 | 0.1958753 | 0.09359675 | 0.1022786 | 0.02800021 | 0.1778539 |
| both-k16-unadjusted | separatedfamily | 1152 | 0.1659067 | 0.07549719 | 0.09040954 | 0.01442634 | 0.1666834 |
| both-k16-unadjusted | socialunrest | 1152 | 0.1125527 | -0.04147092 | 0.1540236 | 0.07478345 | 0.2350161 |
| both-k16-unadjusted | worry | 1152 | 0.3002778 | 0.06666834 | 0.2336094 | 0.1591807 | 0.3062348 |
| both-k16-unadjusted | anger | 1152 | 0.2660105 | 0.0356279 | 0.2303826 | 0.1550838 | 0.3058912 |
| both-k16-unadjusted | disgust | 1152 | 0.2381822 | 0.06597338 | 0.1722089 | 0.09491796 | 0.2526669 |
| both-k16-unadjusted | fear | 1152 | 0.2429933 | 0.04069939 | 0.2022939 | 0.1296292 | 0.2760172 |
| both-k16-unadjusted | anxiety | 1152 | 0.2448275 | 0.112308 | 0.1325195 | 0.05696202 | 0.2059113 |
| both-k16-unadjusted | sadness | 1152 | 0.2369417 | 0.07654134 | 0.1604004 | 0.08553117 | 0.2351156 |
| both-k16-unadjusted | happiness | 1152 | 0.1725765 | 0.04571184 | 0.1268647 | 0.05360558 | 0.1979545 |
| both-k16-unadjusted | relaxation | 1152 | 0.242629 | 0.07583885 | 0.1667902 | 0.09570703 | 0.2404725 |
| both-k16-unadjusted | desire | 1152 | 0.1475443 | 0.03504187 | 0.1125024 | 0.03338467 | 0.192034 |
| both-k32-adjusted | domviolence | 1152 | 0.05087601 | -0.07407021 | 0.1249462 | 0.03777482 | 0.2048783 |
| both-k32-adjusted | financial | 1152 | 0.1295364 | 0.06132426 | 0.06821214 | -0.01638611 | 0.1491142 |
| both-k32-adjusted | gettingbasics | 1152 | 0.1129428 | 0.02318343 | 0.0897594 | 0.009432741 | 0.171685 |
| both-k32-adjusted | losingjob | 1152 | 0.06853798 | 0.03617007 | 0.03236791 | -0.04712516 | 0.1142086 |
| both-k32-adjusted | mental_lovedones | 1152 | 0.08002746 | 0.04500258 | 0.03502488 | -0.04267204 | 0.1072315 |
| both-k32-adjusted | mental_own | 1152 | 0.1546167 | 0.07493136 | 0.07968539 | -0.0002513687 | 0.159021 |
| both-k32-adjusted | physical_lovedones | 1152 | 0.1377828 | 0.06794053 | 0.06984224 | -0.0083703 | 0.1449095 |
| both-k32-adjusted | physical_own | 1152 | 0.1930292 | 0.06024945 | 0.1327797 | 0.05439419 | 0.2075203 |
| both-k32-adjusted | safety_lovedones | 1152 | 0.1100567 | 0.05515472 | 0.054902 | -0.02516492 | 0.1385006 |
| both-k32-adjusted | safety_own | 1152 | 0.1833205 | 0.09359675 | 0.08972378 | 0.01037615 | 0.1705734 |
| both-k32-adjusted | separatedfamily | 1152 | 0.09684436 | 0.07549719 | 0.02134717 | -0.05513472 | 0.1012795 |
| both-k32-adjusted | socialunrest | 1152 | 0.04880653 | -0.04147092 | 0.09027744 | 0.007526866 | 0.1722355 |
| both-k32-adjusted | worry | 1152 | 0.3030118 | 0.06666834 | 0.2363434 | 0.1608426 | 0.3097229 |
| both-k32-adjusted | anger | 1152 | 0.2923684 | 0.0356279 | 0.2567405 | 0.1787074 | 0.3316457 |
| both-k32-adjusted | disgust | 1152 | 0.2648176 | 0.06597338 | 0.1988442 | 0.1149735 | 0.2795835 |
| both-k32-adjusted | fear | 1152 | 0.2253206 | 0.04069939 | 0.1846212 | 0.1110726 | 0.2624284 |
| both-k32-adjusted | anxiety | 1152 | 0.2355795 | 0.112308 | 0.1232715 | 0.04157365 | 0.199088 |
| both-k32-adjusted | sadness | 1152 | 0.2291839 | 0.07654134 | 0.1526425 | 0.07680416 | 0.2306723 |
| both-k32-adjusted | happiness | 1152 | 0.1285903 | 0.04571184 | 0.08287847 | 0.006901538 | 0.1599587 |
| both-k32-adjusted | relaxation | 1152 | 0.1967703 | 0.07583885 | 0.1209315 | 0.04902671 | 0.1998923 |
| both-k32-adjusted | desire | 1152 | 0.1061664 | 0.03504187 | 0.07112452 | -0.005953647 | 0.1503957 |
| both-k32-unadjusted | domviolence | 1152 | 0.0740336 | -0.07407021 | 0.1481038 | 0.06805326 | 0.2266954 |
| both-k32-unadjusted | financial | 1152 | 0.1785771 | 0.06132426 | 0.1172528 | 0.02924534 | 0.2016845 |
| both-k32-unadjusted | gettingbasics | 1152 | 0.0816164 | 0.02318343 | 0.05843297 | -0.02380273 | 0.1397592 |
| both-k32-unadjusted | losingjob | 1152 | 0.0997614 | 0.03617007 | 0.06359132 | -0.01611902 | 0.1438091 |
| both-k32-unadjusted | mental_lovedones | 1152 | 0.1438187 | 0.04500258 | 0.09881609 | 0.02218383 | 0.1754012 |
| both-k32-unadjusted | mental_own | 1152 | 0.200449 | 0.07493136 | 0.1255177 | 0.04358005 | 0.2027275 |
| both-k32-unadjusted | physical_lovedones | 1152 | 0.1831528 | 0.06794053 | 0.1152123 | 0.03457273 | 0.1866032 |
| both-k32-unadjusted | physical_own | 1152 | 0.1944623 | 0.06024945 | 0.1342129 | 0.0589997 | 0.2143007 |
| both-k32-unadjusted | safety_lovedones | 1152 | 0.1534394 | 0.05515472 | 0.09828469 | 0.02081382 | 0.1791902 |
| both-k32-unadjusted | safety_own | 1152 | 0.1947524 | 0.09359675 | 0.1011557 | 0.0246685 | 0.183637 |
| both-k32-unadjusted | separatedfamily | 1152 | 0.1748213 | 0.07549719 | 0.09932412 | 0.02618441 | 0.1747474 |
| both-k32-unadjusted | socialunrest | 1152 | 0.04848005 | -0.04147092 | 0.08995097 | 0.008933946 | 0.1685731 |
| both-k32-unadjusted | worry | 1152 | 0.3444224 | 0.06666834 | 0.2777541 | 0.204699 | 0.3474009 |
| both-k32-unadjusted | anger | 1152 | 0.296378 | 0.0356279 | 0.2607501 | 0.1867849 | 0.3351916 |
| both-k32-unadjusted | disgust | 1152 | 0.2731313 | 0.06597338 | 0.2071579 | 0.1318618 | 0.2841149 |
| both-k32-unadjusted | fear | 1152 | 0.2895351 | 0.04069939 | 0.2488357 | 0.1743742 | 0.3266649 |
| both-k32-unadjusted | anxiety | 1152 | 0.2959291 | 0.112308 | 0.1836212 | 0.1073251 | 0.2583854 |
| both-k32-unadjusted | sadness | 1152 | 0.2604278 | 0.07654134 | 0.1838865 | 0.1012007 | 0.2665921 |
| both-k32-unadjusted | happiness | 1152 | 0.1907417 | 0.04571184 | 0.1450299 | 0.07144487 | 0.2219269 |
| both-k32-unadjusted | relaxation | 1152 | 0.2701217 | 0.07583885 | 0.1942828 | 0.1175761 | 0.2700784 |
| both-k32-unadjusted | desire | 1152 | 0.1374003 | 0.03504187 | 0.1023584 | 0.02626226 | 0.1804375 |
| both-k8-adjusted | domviolence | 1152 | 0.03428815 | -0.07407021 | 0.1083584 | 0.02462704 | 0.1885292 |
| both-k8-adjusted | financial | 1152 | 0.1531217 | 0.06132426 | 0.09179739 | 0.007835127 | 0.1729448 |
| both-k8-adjusted | gettingbasics | 1152 | 0.1128578 | 0.02318343 | 0.08967436 | 0.009038532 | 0.1703552 |
| both-k8-adjusted | losingjob | 1152 | 0.001540962 | 0.03617007 | -0.03462911 | -0.1121041 | 0.04398842 |
| both-k8-adjusted | mental_lovedones | 1152 | 0.06867913 | 0.04500258 | 0.02367655 | -0.05398802 | 0.1007486 |
| both-k8-adjusted | mental_own | 1152 | 0.171898 | 0.07493136 | 0.09696664 | 0.0145881 | 0.1789286 |
| both-k8-adjusted | physical_lovedones | 1152 | 0.06678144 | 0.06794053 | -0.001159097 | -0.08037557 | 0.07341665 |
| both-k8-adjusted | physical_own | 1152 | 0.1259314 | 0.06024945 | 0.06568195 | -0.01573902 | 0.1450831 |
| both-k8-adjusted | safety_lovedones | 1152 | 0.1116722 | 0.05515472 | 0.05651749 | -0.02250171 | 0.1327558 |
| both-k8-adjusted | safety_own | 1152 | 0.1106707 | 0.09359675 | 0.01707394 | -0.06319722 | 0.1027618 |
| both-k8-adjusted | separatedfamily | 1152 | 0.1037139 | 0.07549719 | 0.02821668 | -0.05188782 | 0.1114079 |
| both-k8-adjusted | socialunrest | 1152 | 0.06719511 | -0.04147092 | 0.108666 | 0.02441615 | 0.1874994 |
| both-k8-adjusted | worry | 1152 | 0.2443314 | 0.06666834 | 0.177663 | 0.09873127 | 0.2517184 |
| both-k8-adjusted | anger | 1152 | 0.2643054 | 0.0356279 | 0.2286775 | 0.1486331 | 0.3053746 |
| both-k8-adjusted | disgust | 1152 | 0.2773678 | 0.06597338 | 0.2113945 | 0.131259 | 0.2913712 |
| both-k8-adjusted | fear | 1152 | 0.2127397 | 0.04069939 | 0.1720403 | 0.0955224 | 0.2487093 |
| both-k8-adjusted | anxiety | 1152 | 0.2203934 | 0.112308 | 0.1080855 | 0.02812553 | 0.1836711 |
| both-k8-adjusted | sadness | 1152 | 0.2215321 | 0.07654134 | 0.1449907 | 0.06490584 | 0.2230738 |
| both-k8-adjusted | happiness | 1152 | 0.1076471 | 0.04571184 | 0.06193524 | -0.01806116 | 0.1395278 |
| both-k8-adjusted | relaxation | 1152 | 0.1868052 | 0.07583885 | 0.1109663 | 0.03287094 | 0.1891704 |
| both-k8-adjusted | desire | 1152 | 0.07517031 | 0.03504187 | 0.04012844 | -0.04537262 | 0.1267934 |
| both-k8-unadjusted | domviolence | 1152 | 0.0434734 | -0.07407021 | 0.1175436 | 0.03412208 | 0.1954634 |
| both-k8-unadjusted | financial | 1152 | 0.1382652 | 0.06132426 | 0.07694089 | -0.007674468 | 0.1594218 |
| both-k8-unadjusted | gettingbasics | 1152 | 0.04176591 | 0.02318343 | 0.01858248 | -0.05963542 | 0.09965791 |
| both-k8-unadjusted | losingjob | 1152 | 0.0774746 | 0.03617007 | 0.04130453 | -0.0362442 | 0.1179527 |
| both-k8-unadjusted | mental_lovedones | 1152 | 0.1300081 | 0.04500258 | 0.0850055 | 0.001217633 | 0.1704608 |
| both-k8-unadjusted | mental_own | 1152 | 0.2011434 | 0.07493136 | 0.126212 | 0.04425223 | 0.2163802 |
| both-k8-unadjusted | physical_lovedones | 1152 | 0.1121818 | 0.06794053 | 0.04424131 | -0.03573467 | 0.1210803 |
| both-k8-unadjusted | physical_own | 1152 | 0.1612141 | 0.06024945 | 0.1009647 | 0.01550046 | 0.1817141 |
| both-k8-unadjusted | safety_lovedones | 1152 | 0.1157828 | 0.05515472 | 0.0606281 | -0.02054666 | 0.144849 |
| both-k8-unadjusted | safety_own | 1152 | 0.170236 | 0.09359675 | 0.0766393 | -0.009539053 | 0.1580074 |
| both-k8-unadjusted | separatedfamily | 1152 | 0.134674 | 0.07549719 | 0.05917682 | -0.02014055 | 0.1380785 |
| both-k8-unadjusted | socialunrest | 1152 | 0.09631669 | -0.04147092 | 0.1377876 | 0.05874589 | 0.2152031 |
| both-k8-unadjusted | worry | 1152 | 0.2551122 | 0.06666834 | 0.1884438 | 0.1055272 | 0.2694733 |
| both-k8-unadjusted | anger | 1152 | 0.2710703 | 0.0356279 | 0.2354424 | 0.1551775 | 0.3170621 |
| both-k8-unadjusted | disgust | 1152 | 0.2457418 | 0.06597338 | 0.1797685 | 0.0968994 | 0.2570031 |
| both-k8-unadjusted | fear | 1152 | 0.2144561 | 0.04069939 | 0.1737567 | 0.09267322 | 0.2563867 |
| both-k8-unadjusted | anxiety | 1152 | 0.2287136 | 0.112308 | 0.1164056 | 0.03268187 | 0.194354 |
| both-k8-unadjusted | sadness | 1152 | 0.2225511 | 0.07654134 | 0.1460097 | 0.0645527 | 0.2281076 |
| both-k8-unadjusted | happiness | 1152 | 0.1015802 | 0.04571184 | 0.05586838 | -0.01928392 | 0.1344836 |
| both-k8-unadjusted | relaxation | 1152 | 0.1688273 | 0.07583885 | 0.09298843 | 0.01388356 | 0.1749851 |
| both-k8-unadjusted | desire | 1152 | 0.02745452 | 0.03504187 | -0.007587355 | -0.09148424 | 0.07333896 |

**4. Verdict.** **paired baseline comparison.** 86 of 126 intervals favoured topics, 0 favoured the simple baseline and 40 included zero.

**5. Limit.** Mean log words per text. Worry Waves additionally uses available reader B event valence with training-fold mean imputation. Paired intervals resample writers with their forecasts fixed. Topic counts and text-type adjustments share the same people and folds. The 2,000 writer resamples give pointwise intervals across overlapping conditions. TP117 supplies the original writer-held-out predictions and source-specific outcomes.

**6. Withholding and release.** Individual records, texts, identities and fitted personal weights stay with the source. All available group statistics are reportable under DC.

**7. Tables and code.** [TP156-TP117-waves.json](../../../docs/exchange/r41/block-64/results/TP156-TP117-waves.json) · [w39_week41_plain.py](../../../scripts/w39_week41_plain.py) · [Report builder](../../../scripts/r48_reports.py)
