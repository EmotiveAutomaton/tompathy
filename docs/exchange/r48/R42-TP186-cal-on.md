# R42-TP186-cal-on · Which planted differences did the comparison recover?

**1. Question and prediction.** Which planted differences did the comparison recover? Read the margin from the null cells and require recovery in four out of five simulations.

**2. Source and size.** Class P. Simulated panels using the registered sample settings. Workstation time 0.000119 minutes. 9 simulation cells.

**3. Registered quantities.**

| N_REP | above_band | band_hi_med | cell | design | gain_med | gain_p05 | gain_p95 | met | met_noband | n_events | rrel | s | skill_base_med | step |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 20 | 0.0500 | -0.001245 | NOTHING_ON | ON | -0.002206 | -0.003394 | -0.000547 | 0.0000 | 0.0000 | 1200 | 0.340045 | 0 | 0.428482 | need_after_all |
| 20 | 0.3500 | -0.001183 | CLEANER_ON | ON | -0.001540 | -0.003078 | -0.000712 | 0.0000 | 0.0000 | 1200 | 0.340045 | 0 | 0.431761 | need_after_all |
| 20 | 0.2000 | -0.001065 | CLEANER_r0.4_ON | ON | -0.001683 | -0.003811 | -0.000979 | 0.0000 | 0.0000 | 1200 | 0.4 | 0 | 0.427777 | need_after_all |
| 20 | 0.2000 | 0.000046 | NEED_0.3_ON | ON | -0.000181 | -0.001462 | 0.000183 | 0.0000 | 0.0000 | 1200 | 0.340045 | 0.3 | 0.431172 | need_after_all |
| 20 | 0.8000 | 0.002065 | NEED_0.5_ON | ON | 0.002899 | 0.001474 | 0.004252 | 0.7500 | 0.8500 | 1200 | 0.340045 | 0.5 | 0.433247 | need_after_all |
| 20 | 0.9000 | 0.005508 | NEED_0.8_ON | ON | 0.006683 | 0.004329 | 0.010279 | 0.9000 | 1.0000 | 1200 | 0.340045 | 0.8 | 0.433433 | need_after_all |
| 20 | 1.0000 | 0.009527 | NEED_1.2_ON | ON | 0.012200 | 0.008830 | 0.017731 | 1.0000 | 1.0000 | 1200 | 0.340045 | 1.2 | 0.437486 | need_after_all |
| 20 | 0.7500 | 0.011033 | CLEANER_NOREADERS_ON | ON | 0.013240 | 0.007769 | 0.019083 | 0.7500 | 1.0000 | 1200 | 0.340045 | 0 | 0.360574 | need_after_all |
| 20 | 0.9500 | 0.030445 | NEED_0.8_NOREADERS_ON | ON | 0.035202 | 0.029299 | 0.044097 | 0.9500 | 1.0000 | 1200 | 0.340045 | 0.8 | 0.375586 | need_after_all |

**4. Verdict.** **calibration.** The onlooker margin was -0.000547. Recovery began at 0.8. This unit reuses the joint simulation. Its time covers extraction only.

**5. Limit.** Constructed panels measure sensitivity only. Results depend on the design and simulation counts. Use the registered comparison only. Related rows share sources and cannot count as independent replications.

**6. Withholding and release.** Individual records, texts, identities and fitted personal weights stay with the source. All available group statistics are reportable under DC.

**7. Tables and code.** [TP186-cal-on.json](../../../docs/exchange/r42/block-116/results/TP186-cal-on.json) · [TOMPATHY_0.3_ENGINE_PACKET_2026-12-15.md](../../../TOMPATHY_0.3_ENGINE_PACKET_2026-12-15.md) · [w39_week42_r44_cal.py](../../../scripts/w39_week42_r44_cal.py) · [Report builder](../../../scripts/r48_reports.py)
