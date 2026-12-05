# R41-TP159-TP141-waves · Do topic and tag gains exceed their rotated-head comparisons?

**1. Question and prediction.** Do topic and tag gains exceed their rotated-head comparisons? Compare both incremental gains for each rating at the registered 32 topics.

**2. Source and size.** Class P. Real World Worry Waves. 7,299 reports by 1,152 writers.

**3. Registered quantities.**

| Rating | Gain | Observed | Rotation 2.5% | Rotation 97.5% | Position |
| --- | --- | --- | --- | --- | --- |
| anger | both_minus_extra | 0.07116074 | 0.006039891 | 0.1140571 | inside |
| anger | both_minus_topics | 0.02177283 | 0.008576459 | 0.0932146 | inside |
| anxiety | both_minus_extra | 0.05012011 | 0.005216445 | 0.1304911 | inside |
| anxiety | both_minus_topics | 0.07562446 | 0.008847059 | 0.1130039 | inside |
| desire | both_minus_extra | 0.04242492 | -0.04746252 | 0.04231381 | above |
| desire | both_minus_topics | 0.01036614 | -0.02085712 | 0.08863419 | inside |
| disgust | both_minus_extra | 0.03507704 | -0.00646634 | 0.09436634 | inside |
| disgust | both_minus_topics | 0.02523473 | 0.003837216 | 0.08634142 | inside |
| domviolence | both_minus_extra | 0.04800344 | -0.03514031 | 0.05411166 | inside |
| domviolence | both_minus_topics | -0.008657957 | -0.01787491 | 0.06495304 | inside |
| fear | both_minus_extra | 0.04157569 | 0.009151957 | 0.1315311 | inside |
| fear | both_minus_topics | 0.05082485 | 0.002558445 | 0.09441808 | inside |
| financial | both_minus_extra | 0.02582502 | 0.003745137 | 0.125576 | inside |
| financial | both_minus_topics | -0.002407101 | -0.03382837 | 0.03585162 | inside |
| gettingbasics | both_minus_extra | -0.01872871 | -0.0385442 | 0.05280514 | inside |
| gettingbasics | both_minus_topics | 0.04338586 | -0.02462135 | 0.06528571 | inside |
| happiness | both_minus_extra | 0.02060679 | -0.03186772 | 0.06022504 | inside |
| happiness | both_minus_topics | -0.01464932 | -0.002180636 | 0.09131969 | below |
| losingjob | both_minus_extra | -0.0004894228 | -0.01992295 | 0.06133998 | inside |
| losingjob | both_minus_topics | 0.04105788 | -0.02656589 | 0.0516822 | inside |
| mental_lovedones | both_minus_extra | 0.03163894 | -0.01289441 | 0.06405813 | inside |
| mental_lovedones | both_minus_topics | 0.004139522 | -0.02939615 | 0.06109589 | inside |
| mental_own | both_minus_extra | 0.1017166 | 0.000723762 | 0.09154517 | above |
| mental_own | both_minus_topics | -0.005501628 | -0.01419943 | 0.05644285 | inside |
| physical_lovedones | both_minus_extra | 0.02793463 | 0.005049095 | 0.1018658 | inside |
| physical_lovedones | both_minus_topics | 0.020511 | -0.02944943 | 0.05253107 | inside |
| physical_own | both_minus_extra | 0.04090657 | -0.001359597 | 0.1046852 | inside |
| physical_own | both_minus_topics | 0.03297787 | -0.0169112 | 0.06132259 | inside |
| relaxation | both_minus_extra | 0.04358383 | -0.03742274 | 0.06248912 | inside |
| relaxation | both_minus_topics | 0.01817336 | 0.0221426 | 0.1222887 | below |
| sadness | both_minus_extra | 0.07857001 | 0.0002126353 | 0.1179698 | inside |
| sadness | both_minus_topics | 0.01290673 | 0.003100522 | 0.1046194 | inside |
| safety_lovedones | both_minus_extra | 0.01403052 | -0.002639186 | 0.09445713 | inside |
| safety_lovedones | both_minus_topics | 0.05936914 | -0.02277384 | 0.05434863 | above |
| safety_own | both_minus_extra | 0.001533652 | -0.01281485 | 0.09034713 | inside |
| safety_own | both_minus_topics | 0.03644004 | -0.02209717 | 0.06135439 | inside |
| separatedfamily | both_minus_extra | -0.0320402 | -0.01850434 | 0.08468896 | below |
| separatedfamily | both_minus_topics | 0.05549701 | -0.01601738 | 0.05552419 | inside |
| socialunrest | both_minus_extra | 0.005533312 | -0.02470747 | 0.05432311 | inside |
| socialunrest | both_minus_topics | 0.02165144 | -0.04452846 | 0.04070836 | inside |
| worry | both_minus_extra | 0.04820014 | 0.01354095 | 0.1415989 | inside |
| worry | both_minus_topics | 0.08422369 | 0.007375614 | 0.09099491 | inside |

**4. Verdict.** **rotation reference.** 6 of 42 gains fell outside their rotation bands. All 42 original directional tests missed.

**5. Limit.** Topics may capture the writing task. The original input order defines each writer’s odd and even texts, and tag means use only that half for split-half predictions. Schwartz et al. (2013) reported individual differences in open-vocabulary writing topics.

**6. Withholding and release.** Individual records, texts, identities and fitted personal weights stay with the source. All available group statistics are reportable under DC.

**7. Tables and code.** [TP159-TP141-waves.json](../../../docs/exchange/r41/block-13/results/TP159-TP141-waves.json) · [w39_week41_topics.py](../../../scripts/w39_week41_topics.py) · [Report builder](../../../scripts/r48_reports.py)
