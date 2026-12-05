# R41-TP136-tags · Do the nineteen tags in a writer’s history predict a later stretch of ten openings?

**1. Question and prediction.** Do the nineteen tags in a writer’s history predict a later stretch of ten openings? Compare the writer’s history with another writer’s equally long history and the other writers active at the target dates. Examine drift after removing other writers’ monthly means.

**2. Source and size.** Class P. Open Blog Authorship Corpus, saved Q57 nineteen tags. 98,703 usable openings from 520 writers with at least 150 each. The drift estimate used 98,688 openings.

**3. Registered quantities.**

| Measure | Estimate | Whole-writer 95% lower | Upper | Registered margin | Shuffle passes | Shuffles | Disposition |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Own minus stranger | 0.7910837 | 0.7773051 | 0.8059834 | 0.023 | 0 | 200 | met |
| Own minus dated community | 0.3529159 | 0.3272804 | 0.3817948 | 0.019 | 0 | 200 | met |
| Standing mix added to recent history | 0.4298233 | 0.4106163 | 0.4473741 | unavailable | 0 | 200 | descriptive |
| Own prediction skill | 0.3499924 | 0.3270958 | 0.37371 | unavailable | unavailable | unavailable | reference |
| Last stretch | -0.05834385 | -0.09680973 | -0.01594626 | unavailable | unavailable | unavailable | reference |
| Mean stranger | -0.4410913 | -0.4546449 | -0.4256193 | unavailable | unavailable | unavailable | reference |
| Dated community | -0.002976432 | -0.01520843 | 0.007610484 | unavailable | unavailable | unavailable | reference |
| Blended skill | 0.3714795 | 0.349112 | 0.3949827 | unavailable | unavailable | unavailable | reference |
| Monthly-adjusted growth · returns_to_own | 0.298041 | 0.009046889 | 0.613158 | unavailable | 1 | 200 | operator undecided; calibration required |
| Monthly-adjusted growth · drifts | 0.298041 | 0.009046889 | 0.613158 | unavailable | 0 | 200 | operator undecided; calibration required |
| Monthly-adjusted first step | 0.01824506 | 0.01557598 | 0.02073477 | unavailable | unavailable | unavailable | descriptive |

**4. Verdict.** **both forecast comparisons met.** The writer’s own history beat another writer’s by 0.7911 and the dated community by 0.3529. Both primary rules passed. Head-specific interpretation depends on its rotation control.

**5. Limit.** Monthly adjustment uses all available source openings from other writers. A month without another writer supplies no drift observation. Drift interpretation waits for the source-shape simulation. Text also reflects what happened to the writer. Prior work finds stable differences in language use and changes in well-being set points. The present outcome measures writing.

**6. Withholding and release.** Individual records, texts, identities and fitted personal weights stay with the source. All available group statistics are reportable under DC.

**7. Tables and code.** [TP136-tags.json](../../../docs/exchange/r41/block-23/results/TP136-tags.json) · [w39_week41_setpoint.py](../../../scripts/w39_week41_setpoint.py) · [Report builder](../../../scripts/r48_reports.py)
