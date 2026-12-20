# R42-TP228-tie-words · Can word differences alone improve the style model for ties?

**1. Question and prediction.** Can word differences alone improve the style model for ties? Expanded forecast must save .005 nats with positive lower endpoint. Void at 21 false passes.

**2. Source and size.** Class P. LMArena Arena Human Preference 55K, Apache 2.0. Two previously studied conversation panels. All usable ballots, including identical pairs. Full dialogue is the unit. No separate tie subtypes. Elapsed 660.805 seconds.

**3. Registered quantities.**

| split | subset | ballots | groups | rival nats | expanded nats | gain | lo | hi | false passes |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| draw | all | 19924 | 18319 | 0.6038861 | 0.595979 | 0.007907148 | 0.0064533 | 0.009409145 | 0 |
| draw | at most 2048 | 14392 | 13124 | 0.6160964 | 0.6072617 | 0.008834647 | 0.006880407 | 0.01071481 | unavailable |
| draw | distinct | 19843 | 18274 | 0.6051476 | 0.5969691 | 0.008178502 | 0.006697053 | 0.009658641 | unavailable |
| draw | identical | 81 | 63 | 0.2948627 | 0.3534304 | -0.05856774 | -0.1170011 | 0.01604238 | unavailable |
| draw | multi | 2570 | 2536 | 0.5906969 | 0.5840662 | 0.006630647 | 0.003593036 | 0.009860671 | unavailable |
| draw | over 2048 | 5532 | 5349 | 0.5721201 | 0.566626 | 0.005494178 | 0.003354238 | 0.007602315 | unavailable |
| draw | single | 17354 | 15830 | 0.6058394 | 0.5977432 | 0.008096189 | 0.006481266 | 0.009794318 | unavailable |
| draw | unseen prompt | 17553 | 16973 | 0.5945333 | 0.5881733 | 0.00635998 | 0.004902138 | 0.007853084 | unavailable |
| pooled | all | 7883 | 6938 | 0.6065877 | 0.5982321 | 0.008355595 | 0.005632293 | 0.0110699 | 0 |
| pooled | at most 2048 | 5669 | 4896 | 0.6188997 | 0.6091578 | 0.009741954 | 0.006066676 | 0.0131371 | unavailable |
| pooled | distinct | 7852 | 6916 | 0.6079012 | 0.5995949 | 0.008306307 | 0.005576479 | 0.01094046 | unavailable |
| pooled | identical | 31 | 30 | 0.2738912 | 0.2530514 | 0.0208398 | 0.01219428 | 0.02495671 | unavailable |
| pooled | multi | 996 | 974 | 0.6123401 | 0.6043397 | 0.008000457 | 0.002412311 | 0.01350347 | unavailable |
| pooled | over 2048 | 2214 | 2121 | 0.5750626 | 0.5702568 | 0.004805791 | 0.001090016 | 0.008528473 | unavailable |
| pooled | single | 6887 | 5980 | 0.6057558 | 0.5973489 | 0.008406955 | 0.005337617 | 0.01139671 | unavailable |
| pooled | unseen prompt | 7883 | 6938 | 0.6065877 | 0.5982321 | 0.008355595 | 0.005632293 | 0.0110699 | unavailable |

**4. Verdict.** **Description.** Compare tie against any decision. Swap only the added features across matched whole prompt groups in 200 refits.

**5. Limit.** Both panels were previously seen. Conditional forecast differences say nothing about personal indifference, answer quality or voter history. No ledger row. Earlier exposures and missing evidence remain in force.

**6. Withholding and release.** Individual records, texts, identities and fitted personal weights stay with the source. All available group statistics are reportable under DC.

**7. Tables and code.** [TP228-tie-words.json](../../../docs/exchange/r42/dec19c/block-202/results/TP228-tie-words.json) · [TOMPATHY_0.3_ENGINE_CAMPAIGN_PACKET_2026-12-19.md](../../../TOMPATHY_0.3_ENGINE_CAMPAIGN_PACKET_2026-12-19.md) · [w39_dec19c_ties.py](../../../scripts/w39_dec19c_ties.py) · [spark_cpu-plan.json](../../../docs/exchange/r42/dec19c/block-202/spark_cpu-plan.json) · [REGISTRATION.md](../../../docs/exchange/r42/dec19c/REGISTRATION.md) · [TIES.md](../../../docs/exchange/r42/dec19c/TIES.md) · [Report builder](../../../scripts/r48_reports.py)
