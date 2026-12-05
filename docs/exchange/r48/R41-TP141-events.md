# R41-TP141-events · Do topics and tags each improve forecasts of writers’ traits and event ratings?

**1. Question and prediction.** Do topics and tags each improve forecasts of writers’ traits and event ratings? Measure each addition against the other feature set across held-out writers. Five traits and 22 mean appraisals are reported.

**2. Source and size.** Class P. Crowd-enVENT, recalled events elicited by assigned feelings. 6,600 texts, 2,379 writers and 27 ratings. There were 1,186 writers with texts in both halves.

**3. Registered quantities.**

| Rating | Addition | Writers scored | Gain | 95% lower | 95% upper | Permutation lower | Permutation upper | Passes / 200 shuffles | Split-half correlation |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Openness | Topics added to tags | 2379 | -0.00284609 | -0.03382138 | 0.0285478 | -0.03268137 | 0.05318847 | 0 | 0.1935508 |
| Openness | Tags added to topics | 2379 | -0.04216648 | -0.0724066 | -0.01187409 | -0.04010605 | 0.05032033 | 0 | 0.1935508 |
| Extraversion | Topics added to tags | 2379 | -0.005560162 | -0.03431677 | 0.02158952 | -0.0325004 | 0.03632093 | 0 | 0.09294002 |
| Extraversion | Tags added to topics | 2379 | 0.02679764 | -0.009354407 | 0.06143645 | -0.03464867 | 0.04802936 | 0 | 0.09294002 |
| Agreeableness | Topics added to tags | 2379 | 0.01287874 | -0.01481168 | 0.03933696 | -0.03248146 | 0.03633532 | 0 | 0.1516163 |
| Agreeableness | Tags added to topics | 2379 | -0.000448556 | -0.03094198 | 0.02962508 | -0.03436502 | 0.04549599 | 0 | 0.1516163 |
| Conscientiousness | Topics added to tags | 2379 | -0.004258197 | -0.02739234 | 0.01819683 | -0.03221945 | 0.03717489 | 0 | 0.07963568 |
| Conscientiousness | Tags added to topics | 2379 | 0.02899747 | -0.01136393 | 0.07264964 | -0.03770083 | 0.04350448 | 0 | 0.07963568 |
| Neuroticism | Topics added to tags | 2379 | -0.01554156 | -0.04150729 | 0.008889551 | -0.03379672 | 0.04184467 | 0 | 0.03366546 |
| Neuroticism | Tags added to topics | 2379 | 0.03491351 | -0.003945543 | 0.07141548 | -0.03683639 | 0.04445939 | 0 | 0.03366546 |
| suddenness | Topics added to tags | 2379 | -0.006661029 | -0.02339524 | 0.009545048 | -0.03087693 | 0.04325515 | 0 | 0.1106324 |
| suddenness | Tags added to topics | 2379 | 0.1730973 | 0.1314432 | 0.2163054 | -0.04317107 | 0.04259211 | 0 | 0.1106324 |
| familiarity | Topics added to tags | 2379 | 0.01983787 | -0.0001417094 | 0.04048665 | -0.02971403 | 0.04467131 | 0 | 0.1412435 |
| familiarity | Tags added to topics | 2379 | 0.1256338 | 0.08831518 | 0.1636114 | -0.04089654 | 0.04026016 | 0 | 0.1412435 |
| predict_event | Topics added to tags | 2379 | -0.006581271 | -0.02220851 | 0.008750263 | -0.02990178 | 0.05193853 | 0 | 0.1232895 |
| predict_event | Tags added to topics | 2379 | 0.1123519 | 0.0739144 | 0.1511917 | -0.04346082 | 0.04593591 | 0 | 0.1232895 |
| pleasantness | Topics added to tags | 2379 | 0.007172141 | -0.006939079 | 0.02020664 | -0.0274758 | 0.03740946 | 0 | 0.126241 |
| pleasantness | Tags added to topics | 2379 | 0.3177896 | 0.2725652 | 0.3600056 | -0.03899774 | 0.04386693 | 0 | 0.126241 |
| unpleasantness | Topics added to tags | 2379 | 0.002504934 | -0.0105798 | 0.01569979 | -0.02912898 | 0.03511703 | 0 | 0.129957 |
| unpleasantness | Tags added to topics | 2379 | 0.2792433 | 0.2360746 | 0.3210312 | -0.0363357 | 0.05122594 | 0 | 0.129957 |
| goal_relevance | Topics added to tags | 2379 | 0.02569046 | 0.006011625 | 0.04768685 | -0.02990965 | 0.04466346 | 0 | 0.1494581 |
| goal_relevance | Tags added to topics | 2379 | 0.06556935 | 0.03419923 | 0.09615075 | -0.03898961 | 0.04527857 | 0 | 0.1494581 |
| chance_responsblt | Topics added to tags | 2379 | -0.004121317 | -0.02312764 | 0.01544159 | -0.03309637 | 0.0394535 | 0 | 0.08883362 |
| chance_responsblt | Tags added to topics | 2379 | 0.03616862 | 0.004955262 | 0.0663159 | -0.03551981 | 0.041718 | 0 | 0.08883362 |
| self_responsblt | Topics added to tags | 2379 | -0.00217427 | -0.01645048 | 0.01133426 | -0.02867154 | 0.04565163 | 0 | 0.1760425 |
| self_responsblt | Tags added to topics | 2379 | 0.1601005 | 0.1258322 | 0.196087 | -0.04294021 | 0.04878088 | 0 | 0.1760425 |
| other_responsblt | Topics added to tags | 2379 | 0.02172929 | 0.002839907 | 0.04047163 | -0.02895933 | 0.04270258 | 0 | 0.1242403 |
| other_responsblt | Tags added to topics | 2379 | 0.09916114 | 0.06646508 | 0.1303209 | -0.04134052 | 0.04517128 | 0 | 0.1242403 |
| predict_conseq | Topics added to tags | 2379 | -0.01185242 | -0.0325073 | 0.008864336 | -0.0301858 | 0.04334424 | 0 | 0.1176287 |
| predict_conseq | Tags added to topics | 2379 | 0.05328876 | 0.01391756 | 0.08917992 | -0.03634845 | 0.04839259 | 0 | 0.1176287 |
| goal_support | Topics added to tags | 2379 | 0.004458362 | -0.01128458 | 0.02017077 | -0.03497138 | 0.0468012 | 0 | 0.1610299 |
| goal_support | Tags added to topics | 2379 | 0.2108084 | 0.1708315 | 0.2518993 | -0.03564109 | 0.05241561 | 0 | 0.1610299 |
| urgency | Topics added to tags | 2379 | 0.005055538 | -0.02208296 | 0.03087224 | -0.03324132 | 0.04209703 | 0 | 0.08389803 |
| urgency | Tags added to topics | 2379 | 0.06444787 | 0.03262683 | 0.09836229 | -0.03764392 | 0.04268272 | 0 | 0.08389803 |
| self_control | Topics added to tags | 2379 | 0.01332348 | -0.004508127 | 0.03125539 | -0.02900465 | 0.04287039 | 0 | 0.2005211 |
| self_control | Tags added to topics | 2379 | 0.1196993 | 0.08219586 | 0.1607607 | -0.03491037 | 0.05106955 | 0 | 0.2005211 |
| other_control | Topics added to tags | 2379 | 0.02787608 | 0.006185105 | 0.04893365 | -0.0301306 | 0.04325887 | 0 | 0.1273647 |
| other_control | Tags added to topics | 2379 | 0.03628381 | 0.004474735 | 0.06809816 | -0.03714678 | 0.04862311 | 0 | 0.1273647 |
| chance_control | Topics added to tags | 2379 | 0.02223316 | 0.002848864 | 0.04176071 | -0.03118129 | 0.03968168 | 0 | 0.09866391 |
| chance_control | Tags added to topics | 2379 | 0.0346975 | 0.006821352 | 0.06543453 | -0.03221668 | 0.04528113 | 0 | 0.09866391 |
| accept_conseq | Topics added to tags | 2379 | -0.004720293 | -0.02175722 | 0.01318972 | -0.03278057 | 0.03609254 | 0 | 0.08962418 |
| accept_conseq | Tags added to topics | 2379 | 0.101136 | 0.05700825 | 0.1412105 | -0.04257469 | 0.04680062 | 0 | 0.08962418 |
| standards | Topics added to tags | 2379 | 0.009479279 | -0.007298651 | 0.02711374 | -0.02895506 | 0.04859992 | 0 | 0.1319542 |
| standards | Tags added to topics | 2379 | 0.2122332 | 0.171464 | 0.2559182 | -0.03740312 | 0.04681269 | 0 | 0.1319542 |
| social_norms | Topics added to tags | 2379 | 0.004196528 | -0.008760424 | 0.01789059 | -0.02895548 | 0.04450113 | 0 | 0.1157591 |
| social_norms | Tags added to topics | 2379 | 0.2247299 | 0.1807265 | 0.2702585 | -0.04193644 | 0.05821936 | 0 | 0.1157591 |
| attention | Topics added to tags | 2379 | -0.0217573 | -0.04158158 | -0.002112426 | -0.0335392 | 0.0452874 | 0 | 0.03773152 |
| attention | Tags added to topics | 2379 | 0.1003902 | 0.05897236 | 0.1450255 | -0.03500316 | 0.03890579 | 0 | 0.03773152 |
| not_consider | Topics added to tags | 2379 | 0.01084662 | -0.007242747 | 0.03005491 | -0.03040943 | 0.03829824 | 0 | 0.1087551 |
| not_consider | Tags added to topics | 2379 | 0.1869428 | 0.14299 | 0.2315364 | -0.03642744 | 0.04439183 | 0 | 0.1087551 |
| effort | Topics added to tags | 2379 | -0.006631409 | -0.02286175 | 0.00992656 | -0.03012451 | 0.04572592 | 0 | 0.1113476 |
| effort | Tags added to topics | 2379 | 0.130999 | 0.09153771 | 0.170146 | -0.03657206 | 0.05136976 | 0 | 0.1113476 |
| intensity | Topics added to tags | 2379 | 0.002353534 | -0.01445341 | 0.01925423 | -0.03444798 | 0.03841787 | 0 | 0.1688944 |
| intensity | Tags added to topics | 2379 | 0.1116577 | 0.07435166 | 0.1458294 | -0.04713118 | 0.0446061 | 0 | 0.1688944 |

**4. Verdict.** **descriptive.** For Openness, adding topics gave −.00285 [−.03382, .02855]. Adding tags gave −.04217 [−.07241, −.01187].

**5. Limit.** The full roster includes 1,193 one-text writers. Sixteen topics is the smaller calibrated size. The packet does not specify a primary k for this mixed roster, so all estimates are descriptive. The corresponding simulation reference gains for topics and tags were .1705 and .1438. Schwartz et al. (2013) compared open-vocabulary topics with category-based features in writing.

**6. Withholding and release.** Individual records, texts, identities and fitted personal weights stay with the source. All available group statistics are reportable under DC.

**7. Tables and code.** [TP141-events.json](../../../docs/exchange/r41/block-18/results/TP141-events.json) · [w39_week41_topics.py](../../../scripts/w39_week41_topics.py) · [Report builder](../../../scripts/r48_reports.py)
