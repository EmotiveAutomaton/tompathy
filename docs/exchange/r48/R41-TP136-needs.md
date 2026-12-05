# R41-TP136-needs · Does a writer’s need-mark history predict the next ten openings?

**1. Question and prediction.** Does a writer’s need-mark history predict the next ten openings? Compare the writer’s history with another writer’s equally long history and the other writers active at the target dates. Examine drift after removing other writers’ monthly means.

**2. Source and size.** Class P. Open Blog Authorship Corpus. Reader B's need panel in the Q45 cap. 67,928 usable openings from 393 writers with at least 150 each. The drift estimate used 67,926 openings.

**3. Registered quantities.**

| Measure | Estimate | Whole-writer 95% lower | Upper | Registered margin | Shuffle passes | Shuffles | Disposition |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Own minus stranger | 0.8198028 | 0.7996516 | 0.8401159 | 0.023 | 2 | 200 | met |
| Own minus dated community | 0.3744999 | 0.3291236 | 0.4269965 | 0.019 | 0 | 200 | met |
| Standing mix added to recent history | 0.437242 | 0.4103945 | 0.4643543 | unavailable | 0 | 200 | descriptive |
| Own prediction skill | 0.3612315 | 0.328659 | 0.3945938 | unavailable | unavailable | unavailable | reference |
| Last stretch | -0.05652597 | -0.1112596 | -0.0002288008 | unavailable | unavailable | unavailable | reference |
| Mean stranger | -0.4585713 | -0.4789926 | -0.4372455 | unavailable | unavailable | unavailable | reference |
| Dated community | -0.01336856 | -0.04759326 | 0.01227159 | unavailable | unavailable | unavailable | reference |
| Blended skill | 0.3807161 | 0.3496484 | 0.4121873 | unavailable | unavailable | unavailable | reference |
| Monthly-adjusted growth · returns_to_own | 0.4794808 | -0.07357775 | 1.205888 | unavailable | 0 | 200 | operator undecided; calibration required |
| Monthly-adjusted growth · drifts | 0.4794808 | -0.07357775 | 1.205888 | unavailable | 0 | 200 | operator undecided; calibration required |
| Monthly-adjusted first step | 0.01219933 | 0.008928765 | 0.01560211 | unavailable | unavailable | unavailable | descriptive |

**4. Verdict.** **both forecast comparisons met.** The writer’s own history beat another writer’s by 0.8198 and the dated community by 0.3745. Both primary rules passed.

**5. Limit.** Monthly adjustment uses all available source openings from other writers. A month without another writer supplies no drift observation. Drift interpretation waits for the source-shape simulation. Text also reflects what happened to the writer. Prior work finds stable differences in language use and changes in well-being set points. The present outcome measures writing.

**6. Withholding and release.** Individual records, texts, identities and fitted personal weights stay with the source. All available group statistics are reportable under DC.

**7. Tables and code.** [TP136-needs.json](../../../docs/exchange/r41/block-21/results/TP136-needs.json) · [w39_week41_setpoint.py](../../../scripts/w39_week41_setpoint.py) · [Report builder](../../../scripts/r48_reports.py)
