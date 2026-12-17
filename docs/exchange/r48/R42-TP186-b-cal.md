# R42-TP186-b-cal · Which planted differences did the comparison recover?

**1. Question and prediction.** Which planted differences did the comparison recover? Read the margin from the null cells and require recovery in four out of five simulations.

**2. Source and size.** Class P. Simulated panels using the registered sample settings. Workstation time 10.041486 minutes. 6 simulation cells.

**3. Registered quantities.**

| N_REP | built_med | cell | d0 | d1 | d_med | d_p05 | d_p95 | events_a_med | events_b_med | higher_met | lower_met | pair_med | pair_met | shuffles_mean | void |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 40 | 0.004560 | NOTHING | 0 | 0 | 0.009819 | -0.048628 | 0.056822 | 1191 | 1183 | 0.0250 | 0.0000 | 0.002972 | 0.0000 | 47.48 | 0.0250 |
| 40 | 0.078121 | D_0.1 | 0.1 | 0 | 0.110128 | 0.016007 | 0.173810 | 1180 | 1193 | 0.5500 | 0.0000 | 0.072768 | 0.2500 | 14.28 | 0.1500 |
| 40 | 0.131481 | D_0.2 | 0.2 | 0 | 0.189146 | 0.123928 | 0.254218 | 1182 | 1168 | 1.0000 | 0.0000 | 0.168900 | 0.7750 | 0.25 | 0.0000 |
| 40 | 0.186682 | D_0.3 | 0.3 | 0 | 0.293424 | 0.222864 | 0.365838 | 1185 | 1195 | 1.0000 | 0.0000 | 0.273346 | 1.0000 | 0.00 | 0.0000 |
| 40 | 0.230798 | PAIR | 0.4 | 0.1 | 0.374012 | 0.314284 | 0.430939 | 1191 | 1182 | 1.0000 | 0.0000 | 0.284205 | 1.0000 | 0.00 | 0.0000 |
| 40 | 0.195829 | EQUAL | 0.3 | 0.3 | 0.294423 | 0.232283 | 0.363120 | 1177 | 1186 | 1.0000 | 0.0000 | -0.000447 | 0.0500 | 0.03 | 0.0000 |

**4. Verdict.** **calibration.** The margin was 0.061059. The first recovered difference was 0.2 standard units.

**5. Limit.** Constructed panels measure sensitivity only. Results depend on the design and simulation counts. Use the registered comparison only. Related rows share sources and cannot count as independent replications.

**6. Withholding and release.** Individual records, texts, identities and fitted personal weights stay with the source. All available group statistics are reportable under DC.

**7. Tables and code.** [TP186-b-cal.json](../../../docs/exchange/r42/block-116/results/TP186-b-cal.json) · [TOMPATHY_0.3_ENGINE_PACKET_2026-12-15.md](../../../TOMPATHY_0.3_ENGINE_PACKET_2026-12-15.md) · [w39_week42_r44_cal.py](../../../scripts/w39_week42_r44_cal.py) · [Report builder](../../../scripts/r48_reports.py)
