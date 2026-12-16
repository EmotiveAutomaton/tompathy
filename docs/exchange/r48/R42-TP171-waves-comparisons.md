# R42-TP171-waves-comparisons · Do the Worry Waves comparisons change when readers switch?

**1. Question and prediction.** Do the Worry Waves comparisons change when readers switch? Exchange readers, using W for events and B for narratives. Then use the paired mean, with reliability 2a/(1+a). Compare event tone with length and other readings with length plus tone. Use the original event margins .133747 and .129428 and concern margins .065827 and .097484. Each interval resamples writers 2,000 times. The three shuffle columns count passes.

**2. Source and size.** Class P. UK pandemic Worry Waves. The three comparisons use different outcomes. 603 rated events from 509 writers, 1,152 third-wave concerns, and 7,299 texts from 1,152 writers for the topic comparison. The two event readers correlated .96419 on 606 events.

**3. Registered quantities.**

| Panel | Outcome | Rows | Writers | Call | Lead | Lower 95% | Upper 95% | Corrected lead | Lower 95% | Upper 95% | Adds | Lower 95% | Upper 95% | Lead / 200 | Corrected / 200 | Adds / 200 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| mean | acceptance | 1152 | 1152 | descriptive | -0.05574849 | -0.1106726 | 0 | -0.05678718 | -0.1127716 | 0 | 0.0141388 | -0.008722987 | 0.03803454 | 0 | 0 | 1 |
| mean | body | 1152 | 1152 | gone | -0.188547 | -0.2680116 | -0.1086188 | -0.1935954 | -0.2737567 | -0.1132314 | 0.04859775 | 0.0189632 | 0.08028183 | 0 | 0 | 0 |
| mean | impact-difference | 603 | 509 | gone | -0.2093713 | -0.2794925 | -0.1478407 | -0.2160439 | -0.2862683 | -0.1545947 | 0.02214977 | 0.003650889 | 0.04230977 | 0 | 0 | 15 |
| mean | impact-pleasantness | 603 | 509 | kept | 0.7011058 | 0.6056962 | 0.7533143 | 0.7011058 | 0.6056962 | 0.7533143 | 0.7014803 | 0.6115471 | 0.7509919 | 0 | 0 | 0 |
| mean | money | 1152 | 1152 | gone | -0.154584 | -0.2085136 | -0.0928408 | -0.1575691 | -0.2124019 | -0.09513118 | 0.01349996 | -0.002209448 | 0.03112928 | 0 | 0 | 1 |
| mean | topic-residual | 1152 | 1152 | descriptive | -0.09945137 | -0.1759364 | -0.01335 | -0.1014177 | -0.1786673 | -0.01498877 | 0.02695323 | -0.0002237405 | 0.05369578 | 0 | 0 | 0 |
| swap | acceptance | 1152 | 1152 | descriptive | -0.04371758 | -0.09873809 | 0 | -0.04531351 | -0.1022137 | 0 | 0.01668314 | -0.005557835 | 0.04066434 | 0 | 0 | 0 |
| swap | body | 1152 | 1152 | gone | -0.1546388 | -0.2342743 | -0.07358108 | -0.1633123 | -0.2441202 | -0.08003781 | 0.05689859 | 0.02553114 | 0.08968862 | 0 | 0 | 1 |
| swap | impact-difference | 603 | 509 | gone | -0.1979504 | -0.2691848 | -0.1343806 | -0.2109998 | -0.2822678 | -0.1471037 | 0.02657448 | 0.006887434 | 0.04822882 | 0 | 0 | 5 |
| swap | impact-pleasantness | 603 | 509 | kept | 0.6754111 | 0.5799828 | 0.7292286 | 0.6754111 | 0.5799828 | 0.7292286 | 0.6901449 | 0.6047939 | 0.7383041 | 0 | 0 | 0 |
| swap | money | 1152 | 1152 | gone | -0.1447389 | -0.197912 | -0.08117671 | -0.1502699 | -0.2055038 | -0.08439566 | 0.01528243 | 0.0003303191 | 0.03229993 | 0 | 0 | 5 |
| swap | topic-residual | 1152 | 1152 | descriptive | -0.08874756 | -0.1693097 | -0.001179419 | -0.0922763 | -0.1741259 | -0.004147291 | 0.02699776 | -0.001741773 | 0.05502495 | 0 | 0 | 0 |

**4. Verdict.** **mixed.** Event tone beat length with W (+.67541) and the mean (+.70111). PLAY minus SADNESS trailed length and tone in both panels. The plain comparison also predicted body and money concerns better.

**5. Limit.** Acceptance and the topic residual are descriptive. The mean panel’s PLAY minus SADNESS increment had 15 passing shuffles of 200, triggering a second batch. Its ordinary lead remains negative. There is no calibrated added-skill claim. The original event comparison also favored tone over length. The earlier wave levels and changes remain separate.

**6. Withholding and release.** Individual records, texts, identities and fitted personal weights stay with the source. All available group statistics are reportable under DC.

**7. Tables and code.** [TP171-waves-comparisons.json](../../../docs/exchange/r42/block-85/results/TP171-waves-comparisons.json) · [QUESTIONS.md](../../../docs/exchange/r42/block-85/QUESTIONS.md) · [w39_week42_wave_extension.py](../../../scripts/w39_week42_wave_extension.py) · [w39_week42_lead.py](../../../scripts/w39_week42_lead.py) · [R42-TP163-cal.md](../../../docs/exchange/r48/R42-TP163-cal.md) · [R42-TP163-TP94h.md](../../../docs/exchange/r48/R42-TP163-TP94h.md) · [R42-TP163-TP94g.md](../../../docs/exchange/r48/R42-TP163-TP94g.md) · [R42-TP163-TP119-waves.md](../../../docs/exchange/r48/R42-TP163-TP119-waves.md) · [Report builder](../../../scripts/r48_reports.py)
