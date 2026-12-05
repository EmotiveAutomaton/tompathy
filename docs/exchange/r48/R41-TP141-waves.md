# R41-TP141-waves · Do topics and need tags improve prediction of Worry Waves ratings over each block alone?

**1. Question and prediction.** Do topics and need tags improve prediction of Worry Waves ratings over each block alone? Measure both increments at 32 topics with the separately calibrated .1766 and .1990 margins.

**2. Source and size.** Class P. Real World Worry Waves, the same 21 concern and emotion ratings as the original topic control. 1,152 writers and 7,299 reports. Five writer-disjoint folds and 2,000 whole-writer resamples.

**3. Registered quantities.**

| Rating | Addition | People | Gain | 95% lower | 95% upper | Permuted lower | Permuted upper | Margin | Shuffle passes | Verdict |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| domviolence | topics_add | 1152 | 0.04800344 | -0.008998571 | 0.1087001 | -0.04961829 | 0.07018499 | 0.1766 | 0/200 | missed |
| domviolence | extra_adds | 1152 | -0.008657957 | -0.04333637 | 0.02522752 | -0.0433259 | 0.05838567 | 0.199 | 0/200 | missed |
| financial | topics_add | 1152 | 0.02582502 | -0.01427278 | 0.06748329 | -0.05148589 | 0.07638613 | 0.1766 | 0/200 | missed |
| financial | extra_adds | 1152 | -0.002407101 | -0.04269611 | 0.03555299 | -0.04911654 | 0.06353331 | 0.199 | 0/200 | missed |
| gettingbasics | topics_add | 1152 | -0.01872871 | -0.06304381 | 0.02125215 | -0.05433266 | 0.06956173 | 0.1766 | 0/200 | missed |
| gettingbasics | extra_adds | 1152 | 0.04338586 | 0.0008917096 | 0.0840678 | -0.04358142 | 0.04734623 | 0.199 | 0/200 | missed |
| losingjob | topics_add | 1152 | -0.0004894228 | -0.04429859 | 0.04593954 | -0.06454821 | 0.06857683 | 0.1766 | 0/200 | missed |
| losingjob | extra_adds | 1152 | 0.04105788 | 0.003151833 | 0.07792557 | -0.04810246 | 0.05113137 | 0.199 | 0/200 | missed |
| mental_lovedones | topics_add | 1152 | 0.03163894 | -0.01606509 | 0.07878165 | -0.0577508 | 0.07157881 | 0.1766 | 0/200 | missed |
| mental_lovedones | extra_adds | 1152 | 0.004139522 | -0.03611353 | 0.04319582 | -0.04298138 | 0.05864267 | 0.199 | 0/200 | missed |
| mental_own | topics_add | 1152 | 0.1017166 | 0.04916302 | 0.1582039 | -0.05510023 | 0.06475221 | 0.1766 | 0/200 | missed |
| mental_own | extra_adds | 1152 | -0.005501628 | -0.0298493 | 0.01872483 | -0.05061913 | 0.05191673 | 0.199 | 0/200 | missed |
| physical_lovedones | topics_add | 1152 | 0.02793463 | -0.01253975 | 0.06862182 | -0.05352328 | 0.07682812 | 0.1766 | 0/200 | missed |
| physical_lovedones | extra_adds | 1152 | 0.020511 | -0.02023921 | 0.06240071 | -0.03773044 | 0.05247952 | 0.199 | 0/200 | missed |
| physical_own | topics_add | 1152 | 0.04090657 | -0.002898571 | 0.08533164 | -0.04817714 | 0.06821515 | 0.1766 | 0/200 | missed |
| physical_own | extra_adds | 1152 | 0.03297787 | -0.003248502 | 0.06935981 | -0.04397613 | 0.05568291 | 0.199 | 0/200 | missed |
| safety_lovedones | topics_add | 1152 | 0.01403052 | -0.02504445 | 0.05437595 | -0.05323812 | 0.07571674 | 0.1766 | 0/200 | missed |
| safety_lovedones | extra_adds | 1152 | 0.05936914 | 0.01530919 | 0.1042224 | -0.04583493 | 0.05406256 | 0.199 | 0/200 | missed |
| safety_own | topics_add | 1152 | 0.001533652 | -0.04207804 | 0.04366909 | -0.06446385 | 0.07312899 | 0.1766 | 0/200 | missed |
| safety_own | extra_adds | 1152 | 0.03644004 | 0.0008641845 | 0.07182463 | -0.05013048 | 0.06070347 | 0.199 | 0/200 | missed |
| separatedfamily | topics_add | 1152 | -0.0320402 | -0.07285146 | 0.006930622 | -0.06532653 | 0.07764909 | 0.1766 | 0/200 | missed |
| separatedfamily | extra_adds | 1152 | 0.05549701 | 0.0146075 | 0.09841643 | -0.04707671 | 0.05586468 | 0.199 | 0/200 | missed |
| socialunrest | topics_add | 1152 | 0.005533312 | -0.03877442 | 0.04730282 | -0.05711832 | 0.05840956 | 0.1766 | 0/200 | missed |
| socialunrest | extra_adds | 1152 | 0.02165144 | -0.01871418 | 0.06050348 | -0.04124151 | 0.05312618 | 0.199 | 0/200 | missed |
| worry | topics_add | 1152 | 0.04820014 | 0.01055813 | 0.08442369 | -0.06155187 | 0.05971456 | 0.1766 | 0/200 | missed |
| worry | extra_adds | 1152 | 0.08422369 | 0.04706216 | 0.120286 | -0.0461308 | 0.06125307 | 0.199 | 0/200 | missed |
| anger | topics_add | 1152 | 0.07116074 | 0.0279232 | 0.1170407 | -0.0538061 | 0.06870585 | 0.1766 | 0/200 | missed |
| anger | extra_adds | 1152 | 0.02177283 | -0.004677744 | 0.04730372 | -0.0398846 | 0.05697803 | 0.199 | 0/200 | missed |
| disgust | topics_add | 1152 | 0.03507704 | -0.006831914 | 0.07567705 | -0.05833611 | 0.08034398 | 0.1766 | 0/200 | missed |
| disgust | extra_adds | 1152 | 0.02523473 | -0.0003188958 | 0.0511228 | -0.05246276 | 0.06596032 | 0.199 | 0/200 | missed |
| fear | topics_add | 1152 | 0.04157569 | 0.002653626 | 0.08127027 | -0.05554633 | 0.06951098 | 0.1766 | 0/200 | missed |
| fear | extra_adds | 1152 | 0.05082485 | 0.01510222 | 0.08802642 | -0.05297231 | 0.05418396 | 0.199 | 0/200 | missed |
| anxiety | topics_add | 1152 | 0.05012011 | 0.01048454 | 0.08862576 | -0.06651355 | 0.0808452 | 0.1766 | 0/200 | missed |
| anxiety | extra_adds | 1152 | 0.07562446 | 0.03550639 | 0.1164434 | -0.05072712 | 0.06427816 | 0.199 | 0/200 | missed |
| sadness | topics_add | 1152 | 0.07857001 | 0.03166708 | 0.1243711 | -0.04975091 | 0.08285582 | 0.1766 | 0/200 | missed |
| sadness | extra_adds | 1152 | 0.01290673 | -0.01799496 | 0.04196265 | -0.04316529 | 0.05433775 | 0.199 | 0/200 | missed |
| happiness | topics_add | 1152 | 0.02060679 | -0.02909918 | 0.06661852 | -0.05910015 | 0.09472794 | 0.1766 | 0/200 | missed |
| happiness | extra_adds | 1152 | -0.01464932 | -0.04815398 | 0.01780449 | -0.0403088 | 0.05867834 | 0.199 | 0/200 | missed |
| relaxation | topics_add | 1152 | 0.04358383 | -0.004276423 | 0.09317661 | -0.05254513 | 0.06743239 | 0.1766 | 0/200 | missed |
| relaxation | extra_adds | 1152 | 0.01817336 | -0.01405684 | 0.04970349 | -0.05140607 | 0.05008362 | 0.199 | 0/200 | missed |
| desire | topics_add | 1152 | 0.04242492 | -0.005536169 | 0.09486076 | -0.04625555 | 0.07182936 | 0.1766 | 0/200 | missed |
| desire | extra_adds | 1152 | 0.01036614 | -0.02952627 | 0.04684447 | -0.04640748 | 0.05171825 | 0.199 | 0/200 | missed |

**4. Verdict.** **all 42 operator comparisons missed.** No incremental gain reached its registered rule. For worry, adding topics gained .0482 and adding tags gained .0842.

**5. Limit.** Topics may capture the writing task. The original input order defines each writer’s odd and even texts, and tag means use only that half for split-half predictions. Interpretation specific to the trained tags awaits the matched rotation comparison. Schwartz et al. (2013) studied open-vocabulary topic features and fixed word categories in a different prediction task.

**6. Withholding and release.** Individual records, texts, identities and fitted personal weights stay with the source. All available group statistics are reportable under DC.

**7. Tables and code.** [TP141-waves.json](../../../docs/exchange/r41/block-13/results/TP141-waves.json) · [w39_week41_topics.py](../../../scripts/w39_week41_topics.py) · [Report builder](../../../scripts/r48_reports.py)
