# R42-TP228-transfer · Can penalty heads beat the vote scorer and direct verification?

**1. Question and prediction.** Can penalty heads beat the vote scorer and direct verification? Compare raw success and record each common-filter change.

**2. Source and size.** Class P. LMArena Arena Human Preference 55K, Apache 2.0. Two previously studied conversation panels. Authored instruction cases. 192 menus across 48 bases. 6 require clarification. Elapsed 1.052 seconds.

**3. Registered quantities.**

| method | raw correct | breach | filtered correct | vs vote | lo | hi | vs rule | lo | hi |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| pooled | 14 | 46 | 192 | 0 | 0 | 0 | -0.9270833 | -0.96875 | -0.875 |
| context | 10 | 24 | 192 | -0.02083333 | -0.05208333 | 0 | -0.9479167 | -0.9895833 | -0.90625 |
| rule | 192 | 0 | 192 | 0.9270833 | 0.875 | 0.96875 | 0 | 0 | 0 |
| direct | 192 | 0 | 192 | 0.9270833 | 0.875 | 0.96875 | 0 | 0 | 0 |
| joint | 192 | 0 | 192 | 0.9270833 | 0.875 | 0.96875 | 0 | 0 | 0 |
| constraint | 40 | 10 | 192 | 0.1354167 | 0.07291667 | 0.2083333 | -0.7916667 | -0.875 | -0.7184896 |

**4. Verdict.** **Description.** The six scores face the same five options per case. Estimates are prefilter changes in the probability of success.

**5. Limit.** Diagnostic only. Intervals use 2,000 fixed-score resamples of 48 whole bases. The parser knows the authored grammar. Filtered wins cannot establish a selector advantage. The remaining 192 bases stay sealed. No ledger row. Earlier exposures and missing evidence remain in force.

**6. Withholding and release.** Individual records, texts, identities and fitted personal weights stay with the source. All available group statistics are reportable under DC.

**7. Tables and code.** [TP228-transfer.json](../../../docs/exchange/r42/dec19c/block-178/results/TP228-transfer.json) · [TOMPATHY_0.3_ENGINE_CAMPAIGN_PACKET_2026-12-19.md](../../../TOMPATHY_0.3_ENGINE_CAMPAIGN_PACKET_2026-12-19.md) · [w39_dec19c_transfer.py](../../../scripts/w39_dec19c_transfer.py) · [spark_cpu-plan.json](../../../docs/exchange/r42/dec19c/block-178/spark_cpu-plan.json) · [REGISTRATION.md](../../../docs/exchange/r42/dec19c/REGISTRATION.md) · [Report builder](../../../scripts/r48_reports.py)
