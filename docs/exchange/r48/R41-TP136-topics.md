# R41-TP136-topics · Do the 32 topics in a writer’s history predict a later stretch of ten openings?

**1. Question and prediction.** Do the 32 topics in a writer’s history predict a later stretch of ten openings? Compare the writer’s history with another writer’s equally long history and the other writers active at the target dates. Examine drift after removing other writers’ monthly means.

**2. Source and size.** Class P. Open Blog Authorship Corpus. Unsupervised 32-topic partition fitted on all 138,833 Q57 openings. 98,703 usable openings from 520 writers with at least 150 each. The drift estimate used 98,688 openings.

**3. Registered quantities.**

| Measure | Estimate | Whole-writer 95% lower | Upper | Registered margin | Shuffle passes | Shuffles | Disposition |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Own minus stranger | 0.766693 | 0.7472439 | 0.786753 | 0.023 | 0 | 200 | met |
| Own minus dated community | 0.3468105 | 0.3085454 | 0.3874509 | 0.019 | 0 | 200 | met |
| Standing mix added to recent history | 0.4402234 | 0.4115532 | 0.468711 | unavailable | 0 | 200 | descriptive |
| Own prediction skill | 0.3396171 | 0.3039525 | 0.3776404 | unavailable | unavailable | unavailable | reference |
| Last stretch | -0.07946986 | -0.1413066 | -0.01560065 | unavailable | unavailable | unavailable | reference |
| Mean stranger | -0.427076 | -0.4468753 | -0.4054933 | unavailable | unavailable | unavailable | reference |
| Dated community | -0.00709555 | -0.01917137 | 0.003339832 | unavailable | unavailable | unavailable | reference |
| Blended skill | 0.3607536 | 0.3260934 | 0.3970753 | unavailable | unavailable | unavailable | reference |
| Monthly-adjusted growth · returns_to_own | 0.08154749 | -0.176854 | 0.3593271 | unavailable | 0 | 200 | operator met; calibration required |
| Monthly-adjusted growth · drifts | 0.08154749 | -0.176854 | 0.3593271 | unavailable | 0 | 200 | operator missed; calibration required |
| Monthly-adjusted first step | 0.01309757 | 0.01090436 | 0.01528398 | unavailable | unavailable | unavailable | descriptive |

**4. Verdict.** **both forecast comparisons met.** The writer’s own history beat another writer’s by 0.7667 and the dated community by 0.3468. Both primary rules passed.

**5. Limit.** Monthly adjustment uses all available source openings from other writers. A month without another writer supplies no drift observation. Drift interpretation waits for the source-shape simulation. Text also reflects what happened to the writer. Prior work finds stable differences in language use and changes in well-being set points. The present outcome measures writing.

**6. Withholding and release.** Individual records, texts, identities and fitted personal weights stay with the source. All available group statistics are reportable under DC.

**7. Tables and code.** [TP136-topics.json](../../../docs/exchange/r41/block-21/results/TP136-topics.json) · [w39_week41_setpoint.py](../../../scripts/w39_week41_setpoint.py) · [Report builder](../../../scripts/r48_reports.py)
