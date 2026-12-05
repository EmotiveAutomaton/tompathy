# R41-TP136-channels · Do the ten channels in a writer’s history predict a later stretch of ten openings?

**1. Question and prediction.** Do the ten channels in a writer’s history predict a later stretch of ten openings? Compare the writer’s history with another writer’s equally long history and the other writers active at the target dates. Examine drift after removing other writers’ monthly means.

**2. Source and size.** Class P. Open Blog Authorship Corpus, saved Q57 ten channels. 98,703 usable openings from 520 writers with at least 150 each. The drift estimate used 98,688 openings.

**3. Registered quantities.**

| Measure | Estimate | Whole-writer 95% lower | Upper | Registered margin | Shuffle passes | Shuffles | Disposition |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Own minus stranger | 0.6482987 | 0.6306074 | 0.6672246 | 0.023 | 0 | 200 | met |
| Own minus dated community | 0.275967 | 0.2510503 | 0.3030069 | 0.019 | 0 | 200 | met |
| Standing mix added to recent history | 0.5352708 | 0.5099627 | 0.5598492 | unavailable | 0 | 200 | descriptive |
| Own prediction skill | 0.2714422 | 0.2470508 | 0.297059 | unavailable | unavailable | unavailable | reference |
| Last stretch | -0.2489424 | -0.2943724 | -0.1993808 | unavailable | unavailable | unavailable | reference |
| Mean stranger | -0.3768564 | -0.3966697 | -0.3587007 | unavailable | unavailable | unavailable | reference |
| Dated community | -0.00445945 | -0.01252785 | 0.002883493 | unavailable | unavailable | unavailable | reference |
| Blended skill | 0.2863284 | 0.2628458 | 0.3118722 | unavailable | unavailable | unavailable | reference |
| Monthly-adjusted growth · returns_to_own | 0.02420803 | -0.5822541 | 0.7070008 | unavailable | 0 | 200 | operator undecided; calibration required |
| Monthly-adjusted growth · drifts | 0.02420803 | -0.5822541 | 0.7070008 | unavailable | 0 | 200 | operator undecided; calibration required |
| Monthly-adjusted first step | 0.0003065535 | 0.0001906481 | 0.0004222754 | unavailable | unavailable | unavailable | descriptive |

**4. Verdict.** **both forecast comparisons met.** The writer’s own history beat another writer’s by 0.6483 and the dated community by 0.2760. Both primary rules passed. Head-specific interpretation depends on its rotation control.

**5. Limit.** Monthly adjustment uses all available source openings from other writers. A month without another writer supplies no drift observation. Drift interpretation waits for the source-shape simulation. Text also reflects what happened to the writer. Prior work finds stable differences in language use and changes in well-being set points. The present outcome measures writing.

**6. Withholding and release.** Individual records, texts, identities and fitted personal weights stay with the source. All available group statistics are reportable under DC.

**7. Tables and code.** [TP136-channels.json](../../../docs/exchange/r41/block-23/results/TP136-channels.json) · [w39_week41_setpoint.py](../../../scripts/w39_week41_setpoint.py) · [Report builder](../../../scripts/r48_reports.py)
