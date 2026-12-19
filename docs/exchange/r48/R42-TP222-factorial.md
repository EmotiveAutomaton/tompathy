# R42-TP222-factorial · Can the learned policy reach an exact multi-state optimum?

**1. Question and prediction.** Can the learned policy reach an exact multi-state optimum? Compare validation-selected policy against the shared starting policy and exact optimum.

**2. Source and size.** Class P. Generated fixtures only, under the weekend B registration. Three seeds, 72 fits each, two feature maps, three reward laws and 12 settings. Elapsed 4.319 seconds.

**3. Registered quantities.**

| seed | votes | signal | tau | rate | clip | best step | stop | chosen | validation gain | exact train gap | test gain | KL | entropy | optimism |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 0 | immediate | False | 0.01 | 0.001 | 0.1 | 2000 | 2000 | True | 0.7021248 | 0.1176274 | 0.6929087 | 0.5338429 | 0.4518025 | 0.03162504 |
| 0 | delayed | False | 0.01 | 0.001 | 0.1 | 2000 | 2000 | True | 0.8583456 | 0.117226 | 0.8138595 | 0.6290252 | 0.3428878 | 0.2931495 |
| 0 | tie | False | 0.01 | 0.001 | 0.2 | 2000 | 2000 | True | 0.02025269 | 0.1212573 | -0.1469748 | 0.1989655 | 0.9414099 | -0.1764152 |
| 0 | immediate | True | 0.01 | 0.001 | 0.2 | 2000 | 2000 | True | 0.6956433 | 0.1278555 | 0.6830508 | 0.5965384 | 0.4109995 | 0.1152936 |
| 0 | delayed | True | 0.01 | 0.001 | 0.2 | 2000 | 2000 | True | 1.08 | 0.1188659 | 0.9649596 | 0.6071044 | 0.3963354 | 0.09600423 |
| 0 | tie | True | 0.01 | 0.0001 | 0.1 | 0 | 500 | True | 0 | 0.6530736 | 0 | 0 | 1.080528 | -0.5299899 |
| 1 | immediate | False | 0.01 | 0.001 | 0.1 | 2000 | 2000 | True | 0.7189729 | 0.1165704 | 0.8903885 | 0.492357 | 0.5000664 | -0.2513941 |
| 1 | delayed | False | 0.01 | 0.001 | 0.2 | 2000 | 2000 | True | 0.7111819 | 0.1161956 | 0.7264475 | 0.5493456 | 0.4320182 | 0.2861957 |
| 1 | tie | False | 0.01 | 0.0001 | 0.1 | 0 | 500 | True | 0 | 0.2997427 | 0 | 0 | 1.080528 | 0.08086835 |
| 1 | immediate | True | 0.01 | 0.001 | 0.2 | 2000 | 2000 | True | 0.6973636 | 0.1213483 | 0.8411009 | 0.5294831 | 0.4709351 | -0.1510673 |
| 1 | delayed | True | 0.01 | 0.001 | 0.1 | 2000 | 2000 | True | 0.879827 | 0.1220516 | 0.9309208 | 0.6249203 | 0.3887178 | 0.1680763 |
| 1 | tie | True | 0.01 | 0.0001 | 0.1 | 0 | 500 | True | 0 | 0.4631482 | 0 | 0 | 1.080528 | 0.08086835 |
| 2 | immediate | False | 0.01 | 0.001 | 0.1 | 2000 | 2000 | True | 0.8585789 | 0.1393448 | 0.6309162 | 0.4848628 | 0.5398762 | 0.007045623 |
| 2 | delayed | False | 0.01 | 0.001 | 0.1 | 2000 | 2000 | True | 0.6919333 | 0.1108906 | 0.7505739 | 0.5127886 | 0.4882274 | 0.01104536 |
| 2 | tie | False | 0.01 | 0.001 | 0.1 | 2000 | 2000 | True | 0.1085099 | 0.09535165 | 0.03578672 | 0.05372524 | 1.047237 | 0.2281635 |
| 2 | immediate | True | 0.01 | 0.001 | 0.1 | 2000 | 2000 | True | 0.8319713 | 0.1301402 | 0.6218514 | 0.5314202 | 0.4983689 | 0.04564837 |
| 2 | delayed | True | 0.01 | 0.001 | 0.2 | 2000 | 2000 | True | 0.8956393 | 0.1185544 | 0.9006737 | 0.6002447 | 0.4054228 | 0.03591623 |
| 2 | tie | True | 0.01 | 0.001 | 0.2 | 2000 | 2000 | True | 0.03920269 | 0.1426394 | 0.1361715 | 0.2962966 | 0.8122922 | 0.3289773 |

**4. Verdict.** **Constructed check.** Validation improved in the planted worlds, with a remaining gap to Gibbs. The first tie-world run without the extra signal lost .146975 test objective.

**5. Limit.** Generated reference-action votes. Training normalization differs by feature map. Only within-cell objectives are comparable. No deployment or human benefit test. No ledger row. No change to any previously filed gate.

**6. Withholding and release.** Individual records, texts, identities and fitted personal weights stay with the source. All available group statistics are reportable under DC.

**7. Tables and code.** [TP222-factorial.json](../../../docs/exchange/r42/dec18b/block-140/results/TP222-factorial.json) · [TOMPATHY_0.3_ENGINE_WEEK_PACKET_2026-12-18_B.md](../../../TOMPATHY_0.3_ENGINE_WEEK_PACKET_2026-12-18_B.md) · [w39_dec18b_world.py](../../../scripts/w39_dec18b_world.py) · [spark_cpu-plan.json](../../../docs/exchange/r42/dec18b/block-140/spark_cpu-plan.json) · [Report builder](../../../scripts/r48_reports.py)
