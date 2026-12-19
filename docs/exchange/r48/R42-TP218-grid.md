# R42-TP218-grid · Does reliability error still matter under cost, shift and refusals?

**1. Question and prediction.** Does reliability error still matter under cost, shift and refusals? A stale answer law can sacrifice the entire question benefit.

**2. Source and size.** Class P. Generated fixtures only, under the weekend B registration. Eight traffic streams of 10,000 decisions each, 720 conditions across both policies. Elapsed 7.698 seconds.

**3. Registered quantities.**

| policy | actual | shift | cap | cost | mean questions | refusals per case | net saved | wrong sign | overshoot | move from zero | gain SD |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| adapted | 0.5 | stable | 0.2 | 0.05 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| adapted | 0.5 | reverse | 0.2 | 0.05 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| adapted | 0.5 | flat | 0.2 | 0.05 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| adapted | 0.5 | drift | 0.2 | 0.05 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| fixed | 0.5 | stable | 0.2 | 0.05 | 1982.75 | 0.07442 | -0.1285328 | 0.03361143 | 0.02417977 | 0.01931307 | 0.001590159 |
| fixed | 0.5 | reverse | 0.2 | 0.05 | 1982.75 | 0.07732625 | -0.1257703 | 0.04132038 | 0.02352114 | 0.01879647 | 0.002204467 |
| fixed | 0.5 | flat | 0.2 | 0.05 | 1982.75 | 0.0792425 | -0.1249568 | 0.03384362 | 0.02430614 | 0.01851977 | 0.001489306 |
| fixed | 0.5 | drift | 0.2 | 0.05 | 1982.75 | 0.07577 | -0.1269083 | 0.03740741 | 0.0238716 | 0.01907339 | 0.001746111 |
| adapted | 0.65 | stable | 0.2 | 0.05 | 1975.625 | 0.05215625 | 0.0233923 | 0.009735078 | 0.01599059 | 0.01594379 | 0.0004012763 |
| adapted | 0.65 | reverse | 0.2 | 0.05 | 1975.625 | 0.0646175 | 0.02190876 | 0.02345815 | 0.01438333 | 0.01435172 | 0.002437896 |
| adapted | 0.65 | flat | 0.2 | 0.05 | 1975.625 | 0.06624125 | 0.02271632 | 0.01138451 | 0.01302007 | 0.01296782 | 0.0005222321 |
| adapted | 0.65 | drift | 0.2 | 0.05 | 1975.625 | 0.0581525 | 0.02284716 | 0.01644856 | 0.01521486 | 0.01517453 | 0.001732909 |
| fixed | 0.65 | stable | 0.2 | 0.05 | 1982.75 | 0.07442 | -0.0407366 | 0.023528 | 0.02066768 | 0.01669466 | 0.0007669194 |
| fixed | 0.65 | reverse | 0.2 | 0.05 | 1982.75 | 0.07732625 | -0.02367936 | 0.02892427 | 0.02105004 | 0.01633245 | 0.001704376 |
| fixed | 0.65 | flat | 0.2 | 0.05 | 1982.75 | 0.0792425 | -0.03904767 | 0.02369053 | 0.02122662 | 0.01630653 | 0.0006172776 |
| fixed | 0.65 | drift | 0.2 | 0.05 | 1982.75 | 0.07577 | -0.03197716 | 0.02618519 | 0.02086711 | 0.01652654 | 0.001260388 |
| adapted | 0.75 | stable | 0.2 | 0.05 | 1964.625 | 0.06071625 | 0.05064302 | 0.008245902 | 0.01024568 | 0.01023176 | 0.0007376718 |
| adapted | 0.75 | reverse | 0.2 | 0.05 | 1964.625 | 0.069 | 0.06057673 | 0.01622499 | 0.009480737 | 0.009467632 | 0.001732269 |
| adapted | 0.75 | flat | 0.2 | 0.05 | 1964.625 | 0.07325625 | 0.04852054 | 0.009033858 | 0.008585427 | 0.008566129 | 0.0007880562 |
| adapted | 0.75 | drift | 0.2 | 0.05 | 1964.625 | 0.06472125 | 0.05612095 | 0.01214824 | 0.009873714 | 0.009860363 | 0.00170605 |
| fixed | 0.75 | stable | 0.2 | 0.05 | 1982.75 | 0.07442 | 0.0177942 | 0.01680572 | 0.01832629 | 0.01494906 | 0.0004942898 |
| fixed | 0.75 | reverse | 0.2 | 0.05 | 1982.75 | 0.07732625 | 0.04438129 | 0.02066019 | 0.01940264 | 0.01468977 | 0.001823115 |
| fixed | 0.75 | flat | 0.2 | 0.05 | 1982.75 | 0.0792425 | 0.01822507 | 0.01692181 | 0.0191736 | 0.01483103 | 0.0004388219 |
| fixed | 0.75 | drift | 0.2 | 0.05 | 1982.75 | 0.07577 | 0.0313103 | 0.01870371 | 0.01886412 | 0.01482863 | 0.001244339 |
| adapted | 0.9 | stable | 0.2 | 0.05 | 1982.75 | 0.07442 | 0.1055904 | 0.006722287 | 0.0148142 | 0.01233065 | 0.001073887 |
| adapted | 0.9 | reverse | 0.2 | 0.05 | 1982.75 | 0.07732625 | 0.1464723 | 0.008264077 | 0.01693155 | 0.01222575 | 0.002556379 |
| adapted | 0.9 | flat | 0.2 | 0.05 | 1982.75 | 0.0792425 | 0.1041342 | 0.006768724 | 0.01609408 | 0.01261778 | 0.001210027 |
| adapted | 0.9 | drift | 0.2 | 0.05 | 1982.75 | 0.07577 | 0.1262415 | 0.007481483 | 0.01585962 | 0.01228178 | 0.001699444 |
| fixed | 0.9 | stable | 0.2 | 0.05 | 1982.75 | 0.07442 | 0.1055904 | 0.006722287 | 0.0148142 | 0.01233065 | 0.001073887 |
| fixed | 0.9 | reverse | 0.2 | 0.05 | 1982.75 | 0.07732625 | 0.1464723 | 0.008264077 | 0.01693155 | 0.01222575 | 0.002556379 |
| fixed | 0.9 | flat | 0.2 | 0.05 | 1982.75 | 0.0792425 | 0.1041342 | 0.006768724 | 0.01609408 | 0.01261778 | 0.001210027 |
| fixed | 0.9 | drift | 0.2 | 0.05 | 1982.75 | 0.07577 | 0.1262415 | 0.007481483 | 0.01585962 | 0.01228178 | 0.001699444 |
| adapted | 1 | stable | 0.2 | 0.05 | 1982.375 | 0.07595 | 0.1786802 | 0 | 0.02877504 | 0.01977654 | 0.001682579 |
| adapted | 1 | reverse | 0.2 | 0.05 | 1982.375 | 0.0778775 | 0.2408602 | 0 | 0.04428677 | 0.01974074 | 0.004129825 |
| adapted | 1 | flat | 0.2 | 0.05 | 1982.375 | 0.0792725 | 0.1781583 | 0 | 0.03172205 | 0.01985172 | 0.001808203 |
| adapted | 1 | drift | 0.2 | 0.05 | 1982.375 | 0.07683875 | 0.2100056 | 0 | 0.03652361 | 0.01976104 | 0.002530289 |
| fixed | 1 | stable | 0.2 | 0.05 | 1982.75 | 0.07442 | 0.1641212 | 0 | 0.01247281 | 0.01058504 | 0.001645891 |
| fixed | 1 | reverse | 0.2 | 0.05 | 1982.75 | 0.07732625 | 0.2145329 | 0 | 0.01528415 | 0.01058307 | 0.003224591 |
| fixed | 1 | flat | 0.2 | 0.05 | 1982.75 | 0.0792425 | 0.1614069 | 0 | 0.01404106 | 0.01114229 | 0.001829781 |
| fixed | 1 | drift | 0.2 | 0.05 | 1982.75 | 0.07577 | 0.1895289 | 0 | 0.01385663 | 0.01058388 | 0.002171316 |

**4. Verdict.** **Constructed check.** At .65 reliability, 20% cap, .05 cost and a stable prior, calibrated questions saved .023392 per case and fixed .90 lost .040737.

**5. Limit.** The displayed panel fixes cap and cost. The full grid accompanies this report. Errors are per assigned case from answered questions. Refusal keeps the silent choice. No measured human cost. No ledger row. No change to any previously filed gate.

**6. Withholding and release.** Individual records, texts, identities and fitted personal weights stay with the source. All available group statistics are reportable under DC.

**7. Tables and code.** [TP218-grid.json](../../../docs/exchange/r42/dec18b/block-148/results/TP218-grid.json) · [TOMPATHY_0.3_ENGINE_WEEK_PACKET_2026-12-18_B.md](../../../TOMPATHY_0.3_ENGINE_WEEK_PACKET_2026-12-18_B.md) · [w39_dec18b_grid.py](../../../scripts/w39_dec18b_grid.py) · [spark_cpu-plan.json](../../../docs/exchange/r42/dec18b/block-148/spark_cpu-plan.json) · [Report builder](../../../scripts/r48_reports.py)
