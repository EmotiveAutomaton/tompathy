# TP85-stories · Does SEEKING precede RAGE and SADNESS in recalled loss stories?

**1. Question and prediction.** Does SEEKING precede RAGE and SADNESS in recalled loss stories? The curator predicted SEEKING before RAGE before SADNESS. The theory thread predicted RAGE before SADNESS. The results thread also placed FEAR before SADNESS. The analyst expected no earlier SEEKING centre.

**2. Source and size.** Class P. Hippocorpus V3, recalled-only release. The held release states no dataset licence. R48 permits aggregate reporting. 2,779 recalled stories from 2,662 writers and 49,395 saved sentence readings. 701 loss stories had an exact-length control.

**3. Registered quantities.**

| Group | Sentence count | Stories | Distinct writers |
| --- | --- | --- | --- |
| loss | fourOrMore | 701 | 693 |
| loss | one | 0 | 0 |
| loss | three | 0 | 0 |
| loss | two | 0 | 0 |
| other | fourOrMore | 2078 | 1999 |
| other | one | 0 | 0 |
| other | three | 0 | 0 |
| other | two | 0 | 0 |

| Channel or pair | Loss [95% interval] | Matched other [95% interval] | Difference [95% interval] | Valid writer draws | TP85 interval rule | CX for difference |
| --- | --- | --- | --- | --- | --- | --- |
| FEAR | 0.4528901 [0.4428771, 0.4625755] | 0.4666972 [0.4606722, 0.472444] | -0.01380707 [-0.02574106, -0.002766507] | 1321 | — | unresolved near zero |
| FEAR before SADNESS | 0.02965104 [0.01758392, 0.04167518] | 0.02795143 [0.02002746, 0.03595803] | 0.001699607 [-0.01212878, 0.0166589] | 1321 | unclear | outside the one-SE margin |
| RAGE | 0.4867613 [0.4786265, 0.4947363] | 0.4824639 [0.4770979, 0.4877251] | 0.004297453 [-0.004793578, 0.01432168] | 1321 | — | unresolved near zero |
| RAGE before FEAR | -0.03387122 [-0.04607736, -0.02253124] | -0.01576669 [-0.0227939, -0.008970008] | -0.01810452 [-0.03150451, -0.004927472] | 1321 | against | unresolved near zero |
| RAGE before SADNESS | -0.004220177 [-0.01533416, 0.007078831] | 0.01218474 [0.005215326, 0.01920136] | -0.01640492 [-0.03001825, -0.003573712] | 1321 | against | unresolved near zero |
| SADNESS | 0.4825411 [0.4729037, 0.4921698] | 0.4946486 [0.4888066, 0.5007534] | -0.01210747 [-0.02321956, -0.0007383034] | 1321 | — | unresolved near zero |
| SEEKING | 0.5149459 [0.5070835, 0.5228534] | 0.4998104 [0.4957435, 0.5040875] | 0.01513555 [0.005928083, 0.02421917] | 1321 | — | outside the one-SE margin |
| SEEKING before FEAR | -0.06205581 [-0.07596815, -0.04861148] | -0.03311319 [-0.0405046, -0.02550866] | -0.02894262 [-0.04520985, -0.01354853] | 1321 | against | outside the one-SE margin |
| SEEKING before RAGE | -0.0281846 [-0.04087322, -0.01534739] | -0.0173465 [-0.02498244, -0.01006046] | -0.0108381 [-0.02520988, 0.003730986] | 1321 | unclear | unresolved near zero |
| SEEKING before SADNESS | -0.03240477 [-0.04710202, -0.01751137] | -0.005161755 [-0.01300139, 0.002659163] | -0.02724302 [-0.0427078, -0.01069728] | 1321 | against | outside the one-SE margin |

Sentence counts without both groups: 14, 30. A resample can lose every comparison story at a represented loss length; its contrast is then unavailable. The RAGE-before-SADNESS interval favours the opposite order, but its nearest endpoint is 0.0036 from zero, inside one standard error (0.0069). That direction is unresolved under CX.

**4. Verdict.** **Full chain missed.** SEEKING before RAGE: unclear. RAGE before SADNESS: against. FEAR before SADNESS: unclear.

**5. Limit.**

Limit: Reader B assigned loss from the narrative. Positions in the writing do not measure the order of the writer’s emotions during the original experience.

**6. Withholding and release.** Aggregate counts and numerical estimates. All wording and per-story results stayed on Spark.

**7. Tables and code.** [readers-tp85-stories-2026-11.json](../../../engine/validation/readers-tp85-stories-2026-11.json) · [TP85-stories.md](../../../docs/exchange/result-sheets/TP85-stories.md) · [day_order_a.py](../../../scripts/day_order_a.py) · [day_order_b.py](../../../scripts/day_order_b.py) · [Report builder](../../../scripts/r48_reports.py)
