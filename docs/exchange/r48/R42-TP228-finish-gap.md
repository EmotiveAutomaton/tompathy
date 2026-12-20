# R42-TP228-finish-gap · Does the mix of completion marks explain the length difference?

**1. Question and prediction.** Does the mix of completion marks explain the length difference? Compare the original short-minus-long gain with equal weighting of matching and opposite observed marks.

**2. Source and size.** Class P. LMArena Arena Human Preference 55K, Apache 2.0. Two previously studied conversation panels. Decisive distinct pairs only. Long means at least one answer exceeds 2,048 characters. Elapsed 7.568 seconds.

**3. Registered quantities.**

| split | marks | short n | long n | short groups | long groups | short gain | long gain | difference | lo | hi |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| draw | all | 9693 | 4091 | 9086 | 4009 | 0.05017436 | -0.002507534 | 0.05268189 | 0.04378158 | 0.06188784 |
| draw | both observed | 9497 | 2486 | 8905 | 2464 | 0.05124488 | -0.005373352 | 0.05661823 | 0.04460876 | 0.06888576 |
| draw | match | 6249 | 1688 | 5943 | 1677 | -0.0002532482 | -0.0001048412 | -0.0001484071 | -0.002461825 | 0.002152258 |
| draw | opposite | 3248 | 798 | 3122 | 796 | 0.1503249 | -0.01651777 | 0.1668426 | 0.1303316 | 0.2031839 |
| draw | equal mix | 9497 | 2486 | 8905 | 2464 | 0.07503581 | -0.008311305 | 0.08334711 | 0.06523742 | 0.1014533 |
| pooled | all | 3794 | 1628 | 3410 | 1579 | 0.04595844 | -0.002107852 | 0.04806629 | 0.03384097 | 0.06278033 |
| pooled | both observed | 3711 | 1010 | 3336 | 989 | 0.04692124 | -0.008522073 | 0.05544331 | 0.0371535 | 0.07537325 |
| pooled | match | 2463 | 686 | 2240 | 675 | -0.002450324 | -0.003728585 | 0.001278261 | -0.002701828 | 0.005157491 |
| pooled | opposite | 1248 | 324 | 1177 | 324 | 0.1443589 | -0.01867125 | 0.1630301 | 0.1073746 | 0.2242681 |
| pooled | equal mix | 3711 | 1010 | 3336 | 989 | 0.07095428 | -0.01119992 | 0.08215419 | 0.05362044 | 0.1128117 |

**4. Verdict.** **Description.** Gains are reduced minus full log loss in nats. The difference subtracts long from short. Equal mix uses the counts of all fully marked pairs.

**5. Limit.** Exploratory. Joint intervals resample whole prompt groups 2,000 times on fixed forecasts. Report only comparisons with at least 11 groups per side. Split panels overlap. No causal interpretation or decision threshold. No ledger row. Earlier exposures and missing evidence remain in force.

**6. Withholding and release.** Individual records, texts, identities and fitted personal weights stay with the source. All available group statistics are reportable under DC.

**7. Tables and code.** [TP228-finish-gap.json](../../../docs/exchange/r42/dec19c/block-204/results/TP228-finish-gap.json) · [TOMPATHY_0.3_ENGINE_CAMPAIGN_PACKET_2026-12-19.md](../../../TOMPATHY_0.3_ENGINE_CAMPAIGN_PACKET_2026-12-19.md) · [w39_dec19c_gap.py](../../../scripts/w39_dec19c_gap.py) · [spark_cpu-plan.json](../../../docs/exchange/r42/dec19c/block-204/spark_cpu-plan.json) · [REGISTRATION.md](../../../docs/exchange/r42/dec19c/REGISTRATION.md) · [FINISH_GAP.md](../../../docs/exchange/r42/dec19c/FINISH_GAP.md) · [TP228-completion.json](../../../docs/exchange/r42/dec19c/block-197/results/TP228-completion.json) · [Report builder](../../../scripts/r48_reports.py)
