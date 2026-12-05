# R41-TP151-own · Does a writer’s earlier uptake of suggestions predict later uptake?

**1. Question and prediction.** Does a writer’s earlier uptake of suggestions predict later uptake? Compare later whole sessions with the crowd and a stranger. Examine genre-specific history separately.

**2. Source and size.** Class P. Stanford CoAuthor writing logs, using the original uptake definition. 61 writers and 1,445 sessions in the source. The analysis used 53 eligible writers and 6,079 held-out decisions.

**3. Registered quantities.**

| Genre | Comparison | Writers | Log-loss gain | 95% lower | 95% upper | Shuffle passes | Shuffles | Operator verdict |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Overall | own_over_crowd | 53 | 0.01759976 | 0.007633892 | 0.02805167 | 0 | 200 | met |
| Overall | own_over_stranger | 53 | 0.03420319 | 0.02341161 | 0.04586856 | 11 | 200 | met |
| Overall | specific_over_pooled | 53 | 0.0015051 | -0.001114118 | 0.004219148 | 8 | 200 | descriptive |
| argumentative | own_over_crowd | 38 | 0.02590055 | 0.001144313 | 0.05659554 | unavailable | unavailable | descriptive |
| argumentative | own_over_stranger | 38 | 0.03746356 | 0.01364865 | 0.06591271 | unavailable | unavailable | descriptive |
| creative | own_over_crowd | 41 | 0.01803874 | 0.006099863 | 0.03031202 | unavailable | unavailable | descriptive |
| creative | own_over_stranger | 41 | 0.03641354 | 0.02242271 | 0.05069503 | unavailable | unavailable | descriptive |

**4. Verdict.** **both primary rules met in this cohort.** Personal history improved held-out log loss by .01760 against the crowd and .03420 against strangers. The interval for a genre-specific gain included zero.

**5. Limit.** The last third rounds up separately for each writer using whole sessions and their original session timestamps. Accept and edit both count as uptake under the original baseline definition. Within-session clock irregularities do not affect the date split. The packet permits met or descriptive here. Uptake is one writing habit. The small cohort limits generalization. This is a history of accepting or editing suggestions in a writing task.

**6. Withholding and release.** Individual records, texts, identities and fitted personal weights stay with the source. All available group statistics are reportable under DC.

**7. Tables and code.** [TP151-own.json](../../../docs/exchange/r41/block-26/results/TP151-own.json) · [w39_week41_choice.py](../../../scripts/w39_week41_choice.py) · [Report builder](../../../scripts/r48_reports.py)
