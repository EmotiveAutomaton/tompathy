# R42-TP222-expand · Does the simulated optimizer gap persist under extra seeds?

**1. Question and prediction.** Does the simulated optimizer gap persist under extra seeds? Check generalization against independent synthetic counts and the exact optimum.

**2. Source and size.** Class P. Generated fixtures only, under the weekend B registration. Five additional seeds and 72 fits each. Combined with three initial seeds for the summary. Elapsed 7.211 seconds.

**3. Registered quantities.**

| seed | votes | signal | tau | rate | clip | best step | stop | chosen | validation gain | exact train gap | test gain | KL | entropy | optimism |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 3 | immediate | False | 0.01 | 0.001 | 0.2 | 2000 | 2000 | True | 0.7598686 | 0.1100009 | 0.7424937 | 0.4791618 | 0.5206502 | -0.05774581 |
| 3 | delayed | False | 0.01 | 0.001 | 0.2 | 2000 | 2000 | True | 0.6934298 | 0.109549 | 0.7650691 | 0.4622842 | 0.5518734 | -0.03870611 |
| 3 | tie | False | 0.01 | 0.0001 | 0.1 | 0 | 500 | True | 0 | 0.4761377 | 0 | 0 | 1.080528 | 0.3734488 |
| 3 | immediate | True | 0.01 | 0.001 | 0.2 | 2000 | 2000 | True | 0.7520545 | 0.1181886 | 0.7573214 | 0.5817984 | 0.4173306 | 0.00528542 |
| 3 | delayed | True | 0.01 | 0.001 | 0.1 | 2000 | 2000 | True | 0.9747075 | 0.11783 | 1.013131 | 0.6497395 | 0.3529125 | -0.01391382 |
| 3 | tie | True | 0.01 | 0.0001 | 0.1 | 0 | 500 | True | 0 | 0.5361718 | 0 | 0 | 1.080528 | 0.3734488 |
| 4 | immediate | False | 0.01 | 0.001 | 0.2 | 2000 | 2000 | True | 0.7214102 | 0.1085786 | 0.6635505 | 0.472033 | 0.5293942 | 0.1919747 |
| 4 | delayed | False | 0.01 | 0.001 | 0.1 | 2000 | 2000 | True | 0.7165976 | 0.1173532 | 0.5921361 | 0.5978165 | 0.3795218 | 0.3952865 |
| 4 | tie | False | 0.01 | 0.001 | 0.2 | 2000 | 2000 | True | 0.1241322 | 0.1382551 | -0.4106057 | 0.4452676 | 0.6037887 | 1.202561 |
| 4 | immediate | True | 0.01 | 0.001 | 0.2 | 2000 | 2000 | True | 0.7607704 | 0.1310049 | 0.6655172 | 0.517996 | 0.492399 | 0.207416 |
| 4 | delayed | True | 0.01 | 0.001 | 0.1 | 2000 | 2000 | True | 0.9614859 | 0.118714 | 0.9194976 | 0.6218861 | 0.3829307 | 0.1151971 |
| 4 | tie | True | 0.01 | 0.001 | 0.2 | 2000 | 2000 | True | 0.1269211 | 0.1351428 | -0.3938077 | 0.3971454 | 0.6586777 | 1.188875 |
| 5 | immediate | False | 0.01 | 0.001 | 0.1 | 2000 | 2000 | True | 0.8166985 | 0.1187206 | 0.9018809 | 0.5684679 | 0.4127996 | -0.14993 |
| 5 | delayed | False | 0.01 | 0.001 | 0.1 | 2000 | 2000 | True | 0.7673401 | 0.1066025 | 0.7462134 | 0.4824335 | 0.516302 | -0.161251 |
| 5 | tie | False | 0.01 | 0.001 | 0.1 | 2000 | 2000 | True | 0.05617735 | 0.1008335 | 0.2387718 | 0.2631242 | 0.8191523 | 0.09639849 |
| 5 | immediate | True | 0.01 | 0.001 | 0.2 | 2000 | 2000 | True | 0.7734622 | 0.1174289 | 0.9282695 | 0.5678133 | 0.4309353 | -0.156316 |
| 5 | delayed | True | 0.01 | 0.001 | 0.2 | 2000 | 2000 | True | 0.9798529 | 0.1139824 | 0.9573388 | 0.604996 | 0.4063127 | -0.0812865 |
| 5 | tie | True | 0.01 | 0.001 | 0.1 | 2000 | 2000 | True | 0.08154261 | 0.1190386 | 0.2574971 | 0.4318008 | 0.6373573 | 0.2722236 |
| 6 | immediate | False | 0.01 | 0.001 | 0.2 | 2000 | 2000 | True | 0.7661596 | 0.11271 | 0.8557459 | 0.4875902 | 0.5101186 | -0.1904077 |
| 6 | delayed | False | 0.01 | 0.001 | 0.2 | 2000 | 2000 | True | 0.9270774 | 0.114731 | 0.793378 | 0.5080603 | 0.4874771 | -0.00249663 |
| 6 | tie | False | 0.01 | 0.001 | 0.2 | 2000 | 2000 | True | 0.2043699 | 0.1318717 | -0.1013115 | 0.2797063 | 0.8285503 | 0.2915965 |
| 6 | immediate | True | 0.01 | 0.001 | 0.1 | 2000 | 2000 | True | 0.7628867 | 0.1362879 | 0.9028591 | 0.5295427 | 0.4890686 | -0.2203274 |
| 6 | delayed | True | 0.01 | 0.001 | 0.1 | 2000 | 2000 | True | 1.075882 | 0.116885 | 1.003724 | 0.6363162 | 0.3691209 | 0.02265921 |
| 6 | tie | True | 0.01 | 0.001 | 0.2 | 2000 | 2000 | True | 0.1885236 | 0.1365638 | -0.2082515 | 0.4666481 | 0.6386416 | 0.6067039 |
| 7 | immediate | False | 0.01 | 0.001 | 0.1 | 2000 | 2000 | True | 0.6952807 | 0.1179111 | 0.5984008 | 0.480834 | 0.513451 | 0.08435392 |
| 7 | delayed | False | 0.01 | 0.001 | 0.1 | 2000 | 2000 | True | 0.9352583 | 0.1213999 | 0.7497072 | 0.5498798 | 0.4298404 | 0.2134298 |
| 7 | tie | False | 0.01 | 0.0001 | 0.1 | 0 | 500 | True | 0 | 0.3763373 | 0 | 0 | 1.080528 | -0.03098133 |
| 7 | immediate | True | 0.01 | 0.001 | 0.1 | 2000 | 2000 | True | 0.664135 | 0.1286026 | 0.6291171 | 0.4789481 | 0.5271793 | 0.05302937 |
| 7 | delayed | True | 0.01 | 0.001 | 0.1 | 2000 | 2000 | True | 1.064081 | 0.1159709 | 1.013763 | 0.6127517 | 0.3936821 | 0.07432152 |
| 7 | tie | True | 0.01 | 0.001 | 0.2 | 2000 | 2000 | True | 0.0565937 | 0.121317 | 0.09599666 | 0.2771135 | 0.817669 | 0.2274273 |

**4. Verdict.** **Constructed check.** Across eight seeds and two feature maps, 5 of 16 selected tie policies lost test objective. Descriptive mean train gaps were .1220 and .1161 for immediate and delayed rewards.

**5. Limit.** Each grid and checkpoint is saved separately. Scale is fitted per cell so the mean gap is numerical context only. A tie sample can look rewarding by chance. No ledger row. No change to any previously filed gate.

**6. Withholding and release.** Individual records, texts, identities and fitted personal weights stay with the source. All available group statistics are reportable under DC.

**7. Tables and code.** [TP222-expand.json](../../../docs/exchange/r42/dec18b/block-147/results/TP222-expand.json) · [TOMPATHY_0.3_ENGINE_WEEK_PACKET_2026-12-18_B.md](../../../TOMPATHY_0.3_ENGINE_WEEK_PACKET_2026-12-18_B.md) · [w39_dec18b_world.py](../../../scripts/w39_dec18b_world.py) · [spark_cpu-plan.json](../../../docs/exchange/r42/dec18b/block-147/spark_cpu-plan.json) · [Report builder](../../../scripts/r48_reports.py)
