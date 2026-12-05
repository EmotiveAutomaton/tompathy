# R41-TP141-stories · Do topics and tags each improve forecasts of a recalled-story writer’s Openness?

**1. Question and prediction.** Do topics and tags each improve forecasts of a recalled-story writer’s Openness? Compare each incremental contribution at both registered descriptive topic counts.

**2. Source and size.** Class P. Hippocorpus V3 recalled stories, with the original whole-story vectors and saved tag scores. 2,629 whole recalled stories from 2,589 writers with consistent Openness ratings.

**3. Registered quantities.**

| Topics | Increment | Skill change | 95% lower | 95% upper | Shuffle passes | Shuffles |
| --- | --- | --- | --- | --- | --- | --- |
| 8 | Topics added to tags | -0.01906237 | -0.03192604 | -0.006448442 | 0 | 200 |
| 8 | Tags added to topics | 0.002343567 | -0.03571454 | 0.0403069 | 0 | 200 |
| 16 | Topics added to tags | 0.0001309993 | -0.02192332 | 0.02099177 | 0 | 200 |
| 16 | Tags added to topics | 0.01731985 | -0.0179209 | 0.05243757 | 0 | 200 |

**4. Verdict.** **descriptive.** All four comparisons had zero of 200 shuffle passes.

**5. Limit.** Most writers supplied one recalled story. Both small topic counts are descriptive because the packet specifies no primary count for this mixed roster. Source-shaped calibration is filed beside this result.

**6. Withholding and release.** Individual records, texts, identities and fitted personal weights stay with the source. All available group statistics are reportable under DC.

**7. Tables and code.** [TP141-stories.json](../../../docs/exchange/r41/block-25/results/TP141-stories.json) · [w39_week41_topics.py](../../../scripts/w39_week41_topics.py) · [Report builder](../../../scripts/r48_reports.py)
