# R42-TP215-retain · How much of a selected span survives later operations?

**1. Question and prediction.** How much of a selected span survives later operations? Report partial and complete deletion separately, with censoring.

**2. Source and size.** Class P. CoAuthor (Lee, Liang and Yang), held native logs and TP19 ledger. Local research and aggregate reporting only. 5,699 verified selections, including 1,314 edited insertions. Elapsed 0.457 seconds.

**3. Registered quantities.**

| outcome | operations | chosen | seen | censored | zero | partial | mean left | any loss | minimum | maximum |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| all | 5 | 5699 | 5641 | 58 | 41 | 1019 | 0.9719071 | 0.1879099 | 0.9620158 | 0.972193 |
| all | 20 | 5699 | 5624 | 75 | 54 | 1078 | 0.964678 | 0.2012802 | 0.9519827 | 0.9651429 |
| all | 50 | 5699 | 5565 | 134 | 62 | 1093 | 0.9593061 | 0.2075472 | 0.9367501 | 0.960263 |
| all | end | 5699 | 5699 | 0 | 100 | 1242 | 0.9477396 | 0.2354799 | 0.9477396 | 0.9477396 |
| accept | 5 | 4385 | 4327 | 58 | 1 | 25 | 0.998426 | 0.006008782 | 0.9852199 | 0.9984468 |
| accept | 20 | 4385 | 4317 | 68 | 4 | 36 | 0.9968427 | 0.009265694 | 0.9813843 | 0.9968917 |
| accept | 50 | 4385 | 4274 | 111 | 7 | 42 | 0.9957322 | 0.01146467 | 0.9705266 | 0.9958402 |
| accept | end | 4385 | 4385 | 0 | 21 | 127 | 0.9899333 | 0.03375143 | 0.9899333 | 0.9899333 |
| edit | 5 | 1314 | 1314 | 0 | 40 | 994 | 0.8845803 | 0.7869102 | 0.8845803 | 0.8845803 |
| edit | 20 | 1314 | 1307 | 7 | 50 | 1042 | 0.8584386 | 0.8355011 | 0.8538654 | 0.8591927 |
| edit | 50 | 1314 | 1291 | 23 | 55 | 1051 | 0.8387137 | 0.8567002 | 0.824033 | 0.8415368 |
| edit | end | 1314 | 1314 | 0 | 79 | 1115 | 0.8069334 | 0.9086758 | 0.8069334 | 0.8069334 |

**4. Verdict.** **Description.** At 20 operations 5,624 spans were observable with .964678 mean retention. At session end mean retention was .947740 and 100 spans had disappeared completely.

**5. Limit.** Bounds impute every missing span first as lost and then as intact. No result for rejected alternatives. Deletion cannot distinguish intent, undo and replacement. No ledger row. No change to any previously filed gate.

**6. Withholding and release.** Individual records, texts, identities and fitted personal weights stay with the source. All available group statistics are reportable under DC.

**7. Tables and code.** [TP215-retain.json](../../../docs/exchange/r42/dec18b/block-144/results/TP215-retain.json) · [TOMPATHY_0.3_ENGINE_WEEK_PACKET_2026-12-18_B.md](../../../TOMPATHY_0.3_ENGINE_WEEK_PACKET_2026-12-18_B.md) · [w39_dec18b_selector.py](../../../scripts/w39_dec18b_selector.py) · [workstation_cpu-plan.json](../../../docs/exchange/r42/dec18b/block-144/workstation_cpu-plan.json) · [Report builder](../../../scripts/r48_reports.py)
