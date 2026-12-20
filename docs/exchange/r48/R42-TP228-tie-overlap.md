# R42-TP228-tie-overlap · Does shared prompt vocabulary add information about ties beyond the other cues?

**1. Question and prediction.** Does shared prompt vocabulary add information about ties beyond the other cues? Expanded forecast must save .005 nats with positive lower endpoint. Void at 21 false passes.

**2. Source and size.** Class P. LMArena Arena Human Preference 55K, Apache 2.0. Two previously studied conversation panels. All usable ballots, including identical pairs. Full dialogue is the unit. No separate tie subtypes. Elapsed 5215.365 seconds.

**3. Registered quantities.**

| split | subset | ballots | groups | rival nats | expanded nats | gain | lo | hi | false passes |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| draw | all | 19924 | 18319 | 0.5930033 | 0.5926818 | 0.0003215654 | -4.195703e-05 | 0.0006884765 | 0 |
| draw | at most 2048 | 14392 | 13124 | 0.6036187 | 0.6033932 | 0.0002254673 | -0.000217807 | 0.0006809478 | unavailable |
| draw | distinct | 19843 | 18274 | 0.59402 | 0.5936953 | 0.0003246542 | -4.935032e-05 | 0.0007254596 | unavailable |
| draw | identical | 81 | 63 | 0.3439449 | 0.34438 | -0.0004351271 | -0.0006724978 | -0.0001320423 | unavailable |
| draw | multi | 2570 | 2536 | 0.583065 | 0.5827993 | 0.0002657591 | -0.0005201524 | 0.001075872 | unavailable |
| draw | over 2048 | 5532 | 5349 | 0.5653865 | 0.5648149 | 0.0005715732 | 4.934356e-05 | 0.001097011 | unavailable |
| draw | single | 17354 | 15830 | 0.5944751 | 0.5941453 | 0.0003298299 | -5.597842e-05 | 0.0007480081 | unavailable |
| draw | unseen prompt | 17553 | 16973 | 0.5858526 | 0.5857938 | 5.875435e-05 | -0.0002917178 | 0.0004030911 | unavailable |
| pooled | all | 7883 | 6938 | 0.5961026 | 0.596099 | 3.599121e-06 | -0.0006328376 | 0.0005927246 | 0 |
| pooled | at most 2048 | 5669 | 4896 | 0.6061348 | 0.6061817 | -4.690852e-05 | -0.000810208 | 0.0007190401 | unavailable |
| pooled | distinct | 7852 | 6916 | 0.5974876 | 0.5974813 | 6.228208e-06 | -0.00061005 | 0.0006331393 | unavailable |
| pooled | identical | 31 | 30 | 0.2453047 | 0.2459671 | -0.0006623233 | -0.0008086505 | -0.000355036 | unavailable |
| pooled | multi | 996 | 974 | 0.60337 | 0.60444 | -0.001069963 | -0.002618877 | 0.0004797115 | unavailable |
| pooled | over 2048 | 2214 | 2121 | 0.5704149 | 0.570282 | 0.0001329251 | -0.000806885 | 0.001136209 | unavailable |
| pooled | single | 6887 | 5980 | 0.5950516 | 0.5948927 | 0.000158858 | -0.0005181776 | 0.0008429864 | unavailable |
| pooled | unseen prompt | 7883 | 6938 | 0.5961026 | 0.596099 | 3.599121e-06 | -0.0006328376 | 0.0005927246 | unavailable |

**4. Verdict.** **Description.** Compare tie against any decision. Swap only the added features across matched whole prompt groups in 200 refits.

**5. Limit.** Both panels were previously seen. Conditional forecast differences say nothing about personal indifference, answer quality or voter history. No ledger row. Earlier exposures and missing evidence remain in force.

**6. Withholding and release.** Individual records, texts, identities and fitted personal weights stay with the source. All available group statistics are reportable under DC.

**7. Tables and code.** [TP228-tie-overlap.json](../../../docs/exchange/r42/dec19c/block-204/results/TP228-tie-overlap.json) · [TOMPATHY_0.3_ENGINE_CAMPAIGN_PACKET_2026-12-19.md](../../../TOMPATHY_0.3_ENGINE_CAMPAIGN_PACKET_2026-12-19.md) · [w39_dec19c_ties.py](../../../scripts/w39_dec19c_ties.py) · [spark_cpu-plan.json](../../../docs/exchange/r42/dec19c/block-204/spark_cpu-plan.json) · [REGISTRATION.md](../../../docs/exchange/r42/dec19c/REGISTRATION.md) · [TIES.md](../../../docs/exchange/r42/dec19c/TIES.md) · [Report builder](../../../scripts/r48_reports.py)
