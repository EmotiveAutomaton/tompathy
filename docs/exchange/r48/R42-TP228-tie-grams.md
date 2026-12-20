# R42-TP228-tie-grams · Can character differences improve the style model for ties?

**1. Question and prediction.** Can character differences improve the style model for ties? Expanded forecast must save .005 nats with positive lower endpoint. Void at 21 false passes.

**2. Source and size.** Class P. LMArena Arena Human Preference 55K, Apache 2.0. Two previously studied conversation panels. All usable ballots, including identical pairs. Full dialogue is the unit. No separate tie subtypes. Elapsed 2189.365 seconds.

**3. Registered quantities.**

| split | subset | ballots | groups | rival nats | expanded nats | gain | lo | hi | false passes |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| draw | all | 19924 | 18319 | 0.6038861 | 0.5953338 | 0.008552294 | 0.007019751 | 0.01015373 | 0 |
| draw | at most 2048 | 14392 | 13124 | 0.6160964 | 0.6062408 | 0.009855527 | 0.007752896 | 0.01189537 | unavailable |
| draw | distinct | 19843 | 18274 | 0.6051476 | 0.5963483 | 0.008799311 | 0.007178225 | 0.01041665 | unavailable |
| draw | identical | 81 | 63 | 0.2948627 | 0.3468234 | -0.05196068 | -0.1070263 | 0.01834942 | unavailable |
| draw | multi | 2570 | 2536 | 0.5906969 | 0.5848956 | 0.005801324 | 0.002617319 | 0.009103781 | unavailable |
| draw | over 2048 | 5532 | 5349 | 0.5721201 | 0.5669583 | 0.005161817 | 0.003132232 | 0.007114532 | unavailable |
| draw | single | 17354 | 15830 | 0.6058394 | 0.5968797 | 0.008959693 | 0.007247328 | 0.01072478 | unavailable |
| draw | unseen prompt | 17553 | 16973 | 0.5945333 | 0.5873736 | 0.007159717 | 0.005642631 | 0.008678845 | unavailable |
| pooled | all | 7883 | 6938 | 0.6065877 | 0.5977712 | 0.008816576 | 0.005813643 | 0.01164851 | 0 |
| pooled | at most 2048 | 5669 | 4896 | 0.6188997 | 0.6080463 | 0.01085339 | 0.006688974 | 0.01457286 | unavailable |
| pooled | distinct | 7852 | 6916 | 0.6079012 | 0.5991551 | 0.008746118 | 0.005685101 | 0.01157432 | unavailable |
| pooled | identical | 31 | 30 | 0.2738912 | 0.2472284 | 0.02666281 | 0.01539598 | 0.03202797 | unavailable |
| pooled | multi | 996 | 974 | 0.6123401 | 0.6060546 | 0.006285508 | 0.0004986142 | 0.01219095 | unavailable |
| pooled | over 2048 | 2214 | 2121 | 0.5750626 | 0.5714613 | 0.003601262 | 7.090616e-05 | 0.007347074 | unavailable |
| pooled | single | 6887 | 5980 | 0.6057558 | 0.5965732 | 0.009182619 | 0.005717147 | 0.01229914 | unavailable |
| pooled | unseen prompt | 7883 | 6938 | 0.6065877 | 0.5977712 | 0.008816576 | 0.005813643 | 0.01164851 | unavailable |

**4. Verdict.** **Description.** Compare tie against any decision. Swap only the added features across matched whole prompt groups in 200 refits.

**5. Limit.** Both panels were previously seen. Conditional forecast differences say nothing about personal indifference, answer quality or voter history. No ledger row. Earlier exposures and missing evidence remain in force.

**6. Withholding and release.** Individual records, texts, identities and fitted personal weights stay with the source. All available group statistics are reportable under DC.

**7. Tables and code.** [TP228-tie-grams.json](../../../docs/exchange/r42/dec19c/block-202/results/TP228-tie-grams.json) · [TOMPATHY_0.3_ENGINE_CAMPAIGN_PACKET_2026-12-19.md](../../../TOMPATHY_0.3_ENGINE_CAMPAIGN_PACKET_2026-12-19.md) · [w39_dec19c_ties.py](../../../scripts/w39_dec19c_ties.py) · [spark_cpu-plan.json](../../../docs/exchange/r42/dec19c/block-202/spark_cpu-plan.json) · [REGISTRATION.md](../../../docs/exchange/r42/dec19c/REGISTRATION.md) · [TIES.md](../../../docs/exchange/r42/dec19c/TIES.md) · [Report builder](../../../scripts/r48_reports.py)
