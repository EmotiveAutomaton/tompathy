# R42-TP228-length-balance · Does relative answer length explain the difference between short and long pairs?

**1. Question and prediction.** Does relative answer length explain the difference between short and long pairs? Give shorter, similar and longer finished answers equal weight among opposite marks. Compare the short and long gains.

**2. Source and size.** Class P. LMArena Arena Human Preference 55K, Apache 2.0. Two previously studied conversation panels. 4,046 decisive opposite-mark pairs on draw two and 1,572 in the overlapping pooled panel. Counts on equal bands show the underlying ballots. Elapsed 3.150 seconds.

**3. Registered quantities.**

| split | relative length | short n | long n | short groups | long groups | short win share | long win share | short gain | long gain | difference | lo | hi |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| draw | observed | 3248 | 798 | 3122 | 796 | 0.8038793 | 0.6315789 | 0.1503249 | -0.01651777 | 0.1668426 | 0.1307545 | 0.2056047 |
| draw | finished shorter | 1224 | 321 | 1184 | 321 | 0.7238562 | 0.4610592 | 0.1866041 | -0.08055703 | 0.2671612 | 0.2044895 | 0.3305302 |
| draw | similar | 732 | 223 | 724 | 223 | 0.7896175 | 0.6188341 | 0.143571 | -0.0357428 | 0.1793138 | 0.1065889 | 0.2537878 |
| draw | finished longer | 1292 | 254 | 1273 | 254 | 0.8877709 | 0.8582677 | 0.1197815 | 0.08129241 | 0.03848912 | -0.01264725 | 0.08922613 |
| draw | equal bands | 3248 | 798 | 3122 | 796 | 0.8004149 | 0.6460537 | 0.1499855 | -0.01166914 | 0.1616547 | 0.1256357 | 0.1998822 |
| pooled | observed | 1248 | 324 | 1177 | 324 | 0.7972756 | 0.617284 | 0.1443589 | -0.01867125 | 0.1630301 | 0.1062206 | 0.2236787 |
| pooled | finished shorter | 492 | 147 | 469 | 147 | 0.7235772 | 0.4353741 | 0.1761833 | -0.1014732 | 0.2776565 | 0.1837359 | 0.3756947 |
| pooled | similar | 283 | 76 | 278 | 76 | 0.795053 | 0.6315789 | 0.1375903 | -0.009713449 | 0.1473037 | 0.02241623 | 0.2771822 |
| pooled | finished longer | 473 | 101 | 465 | 101 | 0.8752643 | 0.8712871 | 0.1153058 | 0.09510197 | 0.02020387 | -0.05530708 | 0.1001676 |
| pooled | equal bands | 1248 | 324 | 1177 | 324 | 0.7979648 | 0.6460801 | 0.1430265 | -0.005361562 | 0.148388 | 0.09211677 | 0.2077546 |

**4. Verdict.** **Description.** Win share is the proportion choosing the finished answer. Gain is the reduction in log loss in nats from adding finish information. Intervals resample whole prompts 2,000 times.

**5. Limit.** Equal weighting changes the mix of relative lengths only. Content, model and opportunity to finish can still differ. Exploratory, no causal claim. No ledger row. Earlier exposures and missing evidence remain in force.

**6. Withholding and release.** Individual records, texts, identities and fitted personal weights stay with the source. All available group statistics are reportable under DC.

**7. Tables and code.** [TP228-length-balance.json](../../../docs/exchange/r42/dec19c/block-211/results/TP228-length-balance.json) · [TOMPATHY_0.3_ENGINE_CAMPAIGN_PACKET_2026-12-19.md](../../../TOMPATHY_0.3_ENGINE_CAMPAIGN_PACKET_2026-12-19.md) · [w39_dec19c_sunday.py](../../../scripts/w39_dec19c_sunday.py) · [spark_cpu-plan.json](../../../docs/exchange/r42/dec19c/block-211/spark_cpu-plan.json) · [REGISTRATION.md](../../../docs/exchange/r42/dec19c/REGISTRATION.md) · [SUNDAY_CONTROLS.md](../../../docs/exchange/r42/dec19c/SUNDAY_CONTROLS.md) · [Report builder](../../../scripts/r48_reports.py)
