# R42-TP228-tie-context · Do prompt features improve tie forecasts beyond wording and style?

**1. Question and prediction.** Do prompt features improve tie forecasts beyond wording and style? Expanded forecast must save .005 nats with positive lower endpoint. Void at 21 false passes.

**2. Source and size.** Class P. LMArena Arena Human Preference 55K, Apache 2.0. Two previously studied conversation panels. All usable ballots, including identical pairs. Full dialogue is the unit. No separate tie subtypes. Elapsed 4973.300 seconds.

**3. Registered quantities.**

| split | subset | ballots | groups | rival nats | expanded nats | gain | lo | hi | false passes |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| draw | all | 19924 | 18319 | 0.5934784 | 0.5926818 | 0.0007966537 | 0.0002135495 | 0.00140388 | 0 |
| draw | at most 2048 | 14392 | 13124 | 0.6043163 | 0.6033932 | 0.0009230373 | 0.0003277874 | 0.001501794 | unavailable |
| draw | distinct | 19843 | 18274 | 0.5944967 | 0.5936953 | 0.0008013745 | 0.0001901236 | 0.001406143 | unavailable |
| draw | identical | 81 | 63 | 0.3440202 | 0.34438 | -0.0003598335 | -0.0005560403 | -0.0001093085 | unavailable |
| draw | multi | 2570 | 2536 | 0.5827193 | 0.5827993 | -7.997856e-05 | -0.001880533 | 0.001714192 | unavailable |
| draw | over 2048 | 5532 | 5349 | 0.5652828 | 0.5648149 | 0.0004678554 | -0.00095648 | 0.001883869 | unavailable |
| draw | single | 17354 | 15830 | 0.5950718 | 0.5941453 | 0.0009264765 | 0.0003133603 | 0.001560879 | unavailable |
| draw | unseen prompt | 17553 | 16973 | 0.5859885 | 0.5857938 | 0.0001947057 | -0.0003902686 | 0.0007888751 | unavailable |
| pooled | all | 7883 | 6938 | 0.5963911 | 0.596099 | 0.000292104 | -0.0006349252 | 0.001184205 | 0 |
| pooled | at most 2048 | 5669 | 4896 | 0.6065482 | 0.6061817 | 0.0003664673 | -0.0006279696 | 0.001391768 | unavailable |
| pooled | distinct | 7852 | 6916 | 0.5977781 | 0.5974813 | 0.0002967581 | -0.0006874145 | 0.001210255 | unavailable |
| pooled | identical | 31 | 30 | 0.2450803 | 0.2459671 | -0.0008867168 | -0.001082771 | -0.0004750033 | unavailable |
| pooled | multi | 996 | 974 | 0.6035696 | 0.60444 | -0.0008703813 | -0.00364674 | 0.001969165 | unavailable |
| pooled | over 2048 | 2214 | 2121 | 0.5703837 | 0.570282 | 0.000101695 | -0.002022792 | 0.002188774 | unavailable |
| pooled | single | 6887 | 5980 | 0.595353 | 0.5948927 | 0.000460223 | -0.0005217857 | 0.001433331 | unavailable |
| pooled | unseen prompt | 7883 | 6938 | 0.5963911 | 0.596099 | 0.000292104 | -0.0006349252 | 0.001184205 | unavailable |

**4. Verdict.** **Description.** Compare tie against any decision. Swap only the added features across matched whole prompt groups in 200 refits.

**5. Limit.** Both panels were previously seen. Conditional forecast differences say nothing about personal indifference, answer quality or voter history. No ledger row. Earlier exposures and missing evidence remain in force.

**6. Withholding and release.** Individual records, texts, identities and fitted personal weights stay with the source. All available group statistics are reportable under DC.

**7. Tables and code.** [TP228-tie-context.json](../../../docs/exchange/r42/dec19c/block-202/results/TP228-tie-context.json) · [TOMPATHY_0.3_ENGINE_CAMPAIGN_PACKET_2026-12-19.md](../../../TOMPATHY_0.3_ENGINE_CAMPAIGN_PACKET_2026-12-19.md) · [w39_dec19c_ties.py](../../../scripts/w39_dec19c_ties.py) · [spark_cpu-plan.json](../../../docs/exchange/r42/dec19c/block-202/spark_cpu-plan.json) · [REGISTRATION.md](../../../docs/exchange/r42/dec19c/REGISTRATION.md) · [TIES.md](../../../docs/exchange/r42/dec19c/TIES.md) · [Report builder](../../../scripts/r48_reports.py)
