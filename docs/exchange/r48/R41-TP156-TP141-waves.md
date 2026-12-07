# R41-TP156-TP141-waves · Do the original topic and tag forecasts outperform plain text features?

**1. Question and prediction.** Do the original topic and tag forecasts outperform plain text features? Mean log words per text and mean available reader B pleasantness minus unpleasantness. Missing writer valence receives the scored training fold mean.

**2. Source and size.** Class P. Real World Worry Waves. 1,152 writers and 7,299 texts. Reader B supplied valence for 606 texts from 511 writers.

**3. Registered quantities.**

| Topics | Rating | Forecast | Original skill | Plain skill | Difference | Paired 95% lower | Paired 95% upper |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 32 | domviolence | topics | 0.02945343 | -0.1176991 | 0.1471525 | 0.06737178 | 0.2258761 |
| 32 | domviolence | extra | -0.02720796 | -0.1176991 | 0.09049115 | 0.01292421 | 0.166413 |
| 32 | domviolence | both | 0.02079547 | -0.1176991 | 0.1384946 | 0.05832279 | 0.2148279 |
| 32 | financial | topics | 0.1787428 | 0.04109027 | 0.1376525 | 0.05916258 | 0.2174698 |
| 32 | financial | extra | 0.1505107 | 0.04109027 | 0.1094204 | 0.02823941 | 0.1913169 |
| 32 | financial | both | 0.1763357 | 0.04109027 | 0.1352454 | 0.05629815 | 0.217109 |
| 32 | gettingbasics | topics | 0.06704646 | 0.05779826 | 0.009248198 | -0.0716603 | 0.08894651 |
| 32 | gettingbasics | extra | 0.129161 | 0.05779826 | 0.07136277 | -0.007129203 | 0.1492749 |
| 32 | gettingbasics | both | 0.1104323 | 0.05779826 | 0.05263405 | -0.02420926 | 0.127676 |
| 32 | losingjob | topics | 0.08264326 | 0.03026281 | 0.05238045 | -0.02759351 | 0.128248 |
| 32 | losingjob | extra | 0.1241906 | 0.03026281 | 0.09392776 | 0.01740858 | 0.1677488 |
| 32 | losingjob | both | 0.1237011 | 0.03026281 | 0.09343833 | 0.01499691 | 0.1708557 |
| 32 | mental_lovedones | topics | 0.1193622 | 0.05397732 | 0.06538489 | -0.01022187 | 0.1410751 |
| 32 | mental_lovedones | extra | 0.09186279 | 0.05397732 | 0.03788547 | -0.03917817 | 0.1159019 |
| 32 | mental_lovedones | both | 0.1235017 | 0.05397732 | 0.06952441 | -0.009013074 | 0.1446462 |
| 32 | mental_own | topics | 0.1773297 | 0.06245588 | 0.1148738 | 0.03626134 | 0.1970199 |
| 32 | mental_own | extra | 0.07011143 | 0.06245588 | 0.007655553 | -0.07313386 | 0.0893139 |
| 32 | mental_own | both | 0.1718281 | 0.06245588 | 0.1093722 | 0.0284256 | 0.1914032 |
| 32 | physical_lovedones | topics | 0.1663688 | 0.08689362 | 0.07947514 | 0.001602349 | 0.1542432 |
| 32 | physical_lovedones | extra | 0.1589451 | 0.08689362 | 0.07205151 | -0.005735413 | 0.1473765 |
| 32 | physical_lovedones | both | 0.1868798 | 0.08689362 | 0.09998614 | 0.02122963 | 0.175422 |
| 32 | physical_own | topics | 0.1537519 | 0.05507304 | 0.09867885 | 0.02196037 | 0.1715744 |
| 32 | physical_own | extra | 0.1458232 | 0.05507304 | 0.09075015 | 0.0161373 | 0.166682 |
| 32 | physical_own | both | 0.1867298 | 0.05507304 | 0.1316567 | 0.06141012 | 0.2057345 |
| 32 | safety_lovedones | topics | 0.1241303 | 0.06152662 | 0.06260373 | -0.01986885 | 0.1456829 |
| 32 | safety_lovedones | extra | 0.169469 | 0.06152662 | 0.1079423 | 0.02925482 | 0.1889534 |
| 32 | safety_lovedones | both | 0.1834995 | 0.06152662 | 0.1219729 | 0.04334382 | 0.2025469 |
| 32 | safety_own | topics | 0.1395641 | 0.08594806 | 0.05361602 | -0.0249271 | 0.1289677 |
| 32 | safety_own | extra | 0.1744705 | 0.08594806 | 0.0885224 | 0.008748689 | 0.1692359 |
| 32 | safety_own | both | 0.1760041 | 0.08594806 | 0.09005605 | 0.01267528 | 0.163421 |
| 32 | separatedfamily | topics | 0.1340132 | 0.08197987 | 0.05203334 | -0.02137958 | 0.1283597 |
| 32 | separatedfamily | extra | 0.2215504 | 0.08197987 | 0.1395705 | 0.05868076 | 0.2206312 |
| 32 | separatedfamily | both | 0.1895102 | 0.08197987 | 0.1075303 | 0.03227915 | 0.1849626 |
| 32 | socialunrest | topics | 0.06167247 | 0.01964955 | 0.04202292 | -0.03836989 | 0.1211162 |
| 32 | socialunrest | extra | 0.0777906 | 0.01964955 | 0.05814105 | -0.01522386 | 0.13497 |
| 32 | socialunrest | both | 0.08332391 | 0.01964955 | 0.06367436 | -0.01215625 | 0.1425111 |
| 32 | worry | topics | 0.2752269 | 0.08484685 | 0.1903801 | 0.1169623 | 0.2613638 |
| 32 | worry | extra | 0.3112505 | 0.08484685 | 0.2264036 | 0.153644 | 0.2974867 |
| 32 | worry | both | 0.3594506 | 0.08484685 | 0.2746038 | 0.2018393 | 0.3483608 |
| 32 | anger | topics | 0.2645732 | 0.01768802 | 0.2468852 | 0.1704732 | 0.3250429 |
| 32 | anger | extra | 0.2151853 | 0.01768802 | 0.1974973 | 0.1147697 | 0.2824732 |
| 32 | anger | both | 0.286346 | 0.01768802 | 0.268658 | 0.191628 | 0.3484979 |
| 32 | disgust | topics | 0.2414048 | 0.06032067 | 0.1810841 | 0.09760218 | 0.2598463 |
| 32 | disgust | extra | 0.2315625 | 0.06032067 | 0.1712418 | 0.08420687 | 0.2534702 |
| 32 | disgust | both | 0.2666395 | 0.06032067 | 0.2063189 | 0.1190638 | 0.2846629 |
| 32 | fear | topics | 0.2391315 | 0.05780731 | 0.1813242 | 0.1078866 | 0.2560551 |
| 32 | fear | extra | 0.2483807 | 0.05780731 | 0.1905734 | 0.1091337 | 0.2721653 |
| 32 | fear | both | 0.2899564 | 0.05780731 | 0.2321491 | 0.1575716 | 0.3103979 |
| 32 | anxiety | topics | 0.2310759 | 0.123859 | 0.1072169 | 0.03209746 | 0.1868461 |
| 32 | anxiety | extra | 0.2565802 | 0.123859 | 0.1327212 | 0.04833456 | 0.2147712 |
| 32 | anxiety | both | 0.3067003 | 0.123859 | 0.1828413 | 0.1060219 | 0.2610165 |
| 32 | sadness | topics | 0.23111 | 0.0811008 | 0.1500092 | 0.06938517 | 0.2327264 |
| 32 | sadness | extra | 0.1654467 | 0.0811008 | 0.08434592 | -0.0001568994 | 0.167598 |
| 32 | sadness | both | 0.2440167 | 0.0811008 | 0.1629159 | 0.08234081 | 0.2470763 |
| 32 | happiness | topics | 0.120136 | 0.04534479 | 0.07479117 | -0.001698595 | 0.1557512 |
| 32 | happiness | extra | 0.08487985 | 0.04534479 | 0.03953506 | -0.03873091 | 0.1200676 |
| 32 | happiness | both | 0.1054866 | 0.04534479 | 0.06014185 | -0.01781733 | 0.1423088 |
| 32 | relaxation | topics | 0.1449827 | 0.0716779 | 0.07330484 | -0.002823281 | 0.1498495 |
| 32 | relaxation | extra | 0.1195723 | 0.0716779 | 0.04789437 | -0.03234319 | 0.1270432 |
| 32 | relaxation | both | 0.1631561 | 0.0716779 | 0.0914782 | 0.01529969 | 0.1707236 |
| 32 | desire | topics | 0.05404127 | 0.03824675 | 0.01579452 | -0.05672628 | 0.09619773 |
| 32 | desire | extra | 0.02198249 | 0.03824675 | -0.01626426 | -0.09587188 | 0.06453632 |
| 32 | desire | both | 0.06440741 | 0.03824675 | 0.02616066 | -0.04849707 | 0.1063406 |

**4. Verdict.** **descriptive paired baseline.** Of 63 paired intervals, 39 favoured the original forecast, 0 favoured plain features and 24 included zero.

**5. Limit.** Topics may capture the writing task. The original input order defines each writer’s odd and even texts, and tag means use only that half for split-half predictions. Reader B rated life-event texts only. The source-specific TP141 comparison supplied the original held-out results.

**6. Withholding and release.** Individual records, texts, identities and fitted personal weights stay with the source. All available group statistics are reportable under DC.

**7. Tables and code.** [TP156-TP141-waves.json](../../../docs/exchange/r41/block-56/results/TP156-TP141-waves.json) · [w39_week41_plain.py](../../../scripts/w39_week41_plain.py) · [Report builder](../../../scripts/r48_reports.py)
