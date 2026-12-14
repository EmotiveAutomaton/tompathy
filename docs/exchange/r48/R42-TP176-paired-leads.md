# R42-TP176-paired-leads · Do writers have larger corrected leads on the same appraisals?

**1. Question and prediction.** Do writers have larger corrected leads on the same appraisals? Exploratory. Recover the original held-out predictions using the frozen folds and features. Reproduce the points and intervals. Estimate writer minus observer corrected lead, averaged equally across all 22 outcomes, on the same 2,000 writer draws. Also show each rating with a pointwise interval and identify predict_event as selected after observing the counts.

**2. Source and size.** Class P. The same 1,200 crowd-enVent events and writers. Compare each writer with the mean of the five independent observers. 22 ratings for each of 1,200 matched events and writers.

**3. Registered quantities.**

| Rating | Writer | Five observers | Writer minus observers | Lower 95% | Upper 95% |
| --- | --- | --- | --- | --- | --- |
| Mean | 0.03039649 | 0.01431552 | 0.01608097 | -0.007270128 | 0.03617114 |
| accept_conseq | -0.04010837 | -0.07418809 | 0.03407972 | -0.05431279 | 0.1207492 |
| attention | 0.1286084 | 0.1792326 | -0.05062417 | -0.1454573 | 0.02183218 |
| chance_control | 0.121594 | 0.1633615 | -0.04176744 | -0.1336741 | 0.04516395 |
| chance_responsblt | 0.1599564 | 0.2294136 | -0.06945722 | -0.1490857 | 0.01060406 |
| effort | 0.004283555 | -0.008178776 | 0.01246233 | -0.06811879 | 0.09270086 |
| familiarity | 0.2597724 | 0.209623 | 0.05014938 | -0.02623517 | 0.1253639 |
| goal_relevance | 0.3435953 | 0.3650317 | -0.02143633 | -0.1113921 | 0.04205649 |
| goal_support | -0.2272581 | -0.3067268 | 0.07946862 | 0.02499393 | 0.1381335 |
| intensity | 0.1672358 | 0.239977 | -0.0727412 | -0.1551302 | 0.007854063 |
| not_consider | -0.281439 | -0.3062369 | 0.0247979 | -0.03860533 | 0.0893835 |
| other_control | 0.1946119 | 0.2776948 | -0.0830829 | -0.1674932 | -0.01413715 |
| other_responsblt | 0.311941 | 0.2908618 | 0.02107921 | -0.05004566 | 0.09540219 |
| pleasantness | -0.3252235 | -0.4154289 | 0.0902054 | 0.04387094 | 0.1381313 |
| predict_conseq | 0.06335431 | -0.01822667 | 0.08158098 | 0.001858443 | 0.155745 |
| predict_event | 0.09894831 | 0.03068285 | 0.06826546 | -0.007532197 | 0.139988 |
| self_control | 0.01963707 | 0.04414167 | -0.0245046 | -0.1026167 | 0.0472018 |
| self_responsblt | 0.05046118 | 0.004899572 | 0.04556161 | -0.01101281 | 0.1035802 |
| social_norms | -0.01646855 | -0.1082222 | 0.09175361 | 0.02582348 | 0.1578781 |
| standards | -0.2098989 | -0.3160495 | 0.1061506 | 0.04641178 | 0.1672428 |
| suddenness | 0.03487103 | 0.05423838 | -0.01936735 | -0.08784934 | 0.04777182 |
| unpleasantness | -0.2978247 | -0.3954508 | 0.09762607 | 0.04994497 | 0.1435647 |
| urgency | 0.1080731 | 0.1744915 | -0.06641839 | -0.1527097 | 0.01719782 |

**4. Verdict.** **exploratory.** Writer minus observer mean corrected lead was 0.01608 (95% interval -0.00727 to 0.03617). The difference for predict_event was 0.06827 (95% interval -0.00753 to 0.13999). Neither interval excludes zero.

**5. Limit.** Differences in the reliability of self-reports and observer means remain. Individual intervals are descriptive, pointwise and unadjusted. The original count test stands. The registered count is 10 retained writer outcomes and 9 retained observer outcomes. Only predict_event differs in retained status. Different threshold decisions need not imply a difference in size.

**6. Withholding and release.** Individual records, texts, identities and fitted personal weights stay with the source. All available group statistics are reportable under DC.

**7. Tables and code.** [TP176-paired-leads.json](../../../docs/exchange/r42/block-42/results/TP176-paired-leads.json) · [w39_week42_writer_pair_registration.json](../../../scripts/w39_week42_writer_pair_registration.json) · [w39_week42_writer_pair.py](../../../scripts/w39_week42_writer_pair.py) · [R42-TP176-readers.md](../../../docs/exchange/r48/R42-TP176-readers.md) · [Report builder](../../../scripts/r48_reports.py)
