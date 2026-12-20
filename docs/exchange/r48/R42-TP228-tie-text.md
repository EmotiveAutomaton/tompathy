# R42-TP228-tie-text · Can answer wording predict ties beyond style and identical answers?

**1. Question and prediction.** Can answer wording predict ties beyond style and identical answers? Expanded forecast must save .005 nats with positive lower endpoint. Void at 21 false passes.

**2. Source and size.** Class P. LMArena Arena Human Preference 55K, Apache 2.0. Two previously studied conversation panels. All usable ballots, including identical pairs. Full dialogue is the unit. No separate tie subtypes. Elapsed 4442.828 seconds.

**3. Registered quantities.**

| split | subset | ballots | groups | rival nats | expanded nats | gain | lo | hi | false passes |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| draw | all | 19924 | 18319 | 0.6038861 | 0.5934784 | 0.01040772 | 0.008479699 | 0.01239702 | 0 |
| draw | at most 2048 | 14392 | 13124 | 0.6160964 | 0.6043163 | 0.0117801 | 0.009195494 | 0.01425175 | unavailable |
| draw | distinct | 19843 | 18274 | 0.6051476 | 0.5944967 | 0.01065087 | 0.008720528 | 0.0126426 | unavailable |
| draw | identical | 81 | 63 | 0.2948627 | 0.3440202 | -0.04915748 | -0.1027166 | 0.01922907 | unavailable |
| draw | multi | 2570 | 2536 | 0.5906969 | 0.5827193 | 0.00797759 | 0.004172514 | 0.01196125 | unavailable |
| draw | over 2048 | 5532 | 5349 | 0.5721201 | 0.5652828 | 0.006837352 | 0.00419708 | 0.009363332 | unavailable |
| draw | single | 17354 | 15830 | 0.6058394 | 0.5950718 | 0.0107676 | 0.008748032 | 0.01292503 | unavailable |
| draw | unseen prompt | 17553 | 16973 | 0.5945333 | 0.5859885 | 0.008544802 | 0.006635294 | 0.01039764 | unavailable |
| pooled | all | 7883 | 6938 | 0.6065877 | 0.5963911 | 0.01019662 | 0.006600441 | 0.0137023 | 0 |
| pooled | at most 2048 | 5669 | 4896 | 0.6188997 | 0.6065482 | 0.01235155 | 0.007531981 | 0.01689045 | unavailable |
| pooled | distinct | 7852 | 6916 | 0.6079012 | 0.5977781 | 0.01012313 | 0.006352225 | 0.01360585 | unavailable |
| pooled | identical | 31 | 30 | 0.2738912 | 0.2450803 | 0.02881091 | 0.01655098 | 0.03464897 | unavailable |
| pooled | multi | 996 | 974 | 0.6123401 | 0.6035696 | 0.008770562 | 0.001785983 | 0.01597926 | unavailable |
| pooled | over 2048 | 2214 | 2121 | 0.5750626 | 0.5703837 | 0.004678889 | 0.0001001112 | 0.009372118 | unavailable |
| pooled | single | 6887 | 5980 | 0.6057558 | 0.595353 | 0.01040286 | 0.006343122 | 0.01425201 | unavailable |
| pooled | unseen prompt | 7883 | 6938 | 0.6065877 | 0.5963911 | 0.01019662 | 0.006600441 | 0.0137023 | unavailable |

**4. Verdict.** **Description.** Compare tie against any decision. Swap only the added features across matched whole prompt groups in 200 refits.

**5. Limit.** Both panels were previously seen. Conditional forecast differences say nothing about personal indifference, answer quality or voter history. No ledger row. Earlier exposures and missing evidence remain in force.

**6. Withholding and release.** Individual records, texts, identities and fitted personal weights stay with the source. All available group statistics are reportable under DC.

**7. Tables and code.** [TP228-tie-text.json](../../../docs/exchange/r42/dec19c/block-202/results/TP228-tie-text.json) · [TOMPATHY_0.3_ENGINE_CAMPAIGN_PACKET_2026-12-19.md](../../../TOMPATHY_0.3_ENGINE_CAMPAIGN_PACKET_2026-12-19.md) · [w39_dec19c_ties.py](../../../scripts/w39_dec19c_ties.py) · [spark_cpu-plan.json](../../../docs/exchange/r42/dec19c/block-202/spark_cpu-plan.json) · [REGISTRATION.md](../../../docs/exchange/r42/dec19c/REGISTRATION.md) · [TIES.md](../../../docs/exchange/r42/dec19c/TIES.md) · [Report builder](../../../scripts/r48_reports.py)
