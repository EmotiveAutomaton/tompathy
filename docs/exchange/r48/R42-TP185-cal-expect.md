# R42-TP185-cal-expect · Which planted differences did the comparison recover?

**1. Question and prediction.** Which planted differences did the comparison recover? Read the margin from the null cells and require recovery in four out of five simulations.

**2. Source and size.** Class P. Simulated panels using the registered sample settings. Workstation time 2.073599 minutes. 8 simulation cells.

**3. Registered quantities.**

| N_REP | a_sd | above | amf_above | amf_med | amf_met | amf_p95 | below | cell | est_med | est_p05 | est_p95 | form | met | missing | mu_anger | pairs_med | people_med | shuffled_out | void |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 20 | 1.000000 | 0.0000 | 0.0500 | -0.007041 | 0.0500 | 0.117034 | 0.0000 | NOTHING | -0.011182 | -0.120903 | 0.082566 | three | 0.0000 | 0.000000 | 0.000000 | 11884.500000 | 1013.000000 | 1.0000 | 0.0000 |
| 20 | 2.000000 | 0.0000 | 0.0500 | 0.008363 | 0.0500 | 0.146109 | 0.0000 | PERSON | -0.002056 | -0.158160 | 0.123970 | three | 0.0000 | 0.000000 | 0.000000 | 9935.500000 | 881.000000 | 1.0000 | 0.0000 |
| 20 | 1.000000 | 0.1000 | 0.0500 | -0.014707 | 0.0500 | 0.160475 | 0.0000 | MISSING | -0.046201 | -0.105759 | 0.181857 | three | 0.0500 | 0.058570 | 0.000000 | 10449.000000 | 998.000000 | 0.9500 | 0.0000 |
| 20 | 1.000000 | 0.1000 | 0.1500 | 0.115291 | 0.1500 | 0.200000 | 0.0000 | DIFF_0.1 | 0.074900 | 0.008132 | 0.177721 | three | 0.0500 | 0.000000 | 0.100000 | 11955.000000 | 1014.000000 | 0.9000 | 0.0000 |
| 20 | 1.000000 | 0.6000 | 0.6500 | 0.201140 | 0.6500 | 0.296949 | 0.0000 | DIFF_0.2 | 0.194689 | 0.086784 | 0.323537 | three | 0.5000 | 0.000000 | 0.200000 | 11919.000000 | 1014.000000 | 0.4500 | 0.0000 |
| 20 | 1.000000 | 1.0000 | 1.0000 | 0.272141 | 1.0000 | 0.470443 | 0.0000 | DIFF_0.3 | 0.290009 | 0.188849 | 0.443705 | three | 0.9500 | 0.000000 | 0.300000 | 12030.500000 | 1020.000000 | 0.0000 | 0.0000 |
| 20 | 1.000000 | 1.0000 | 1.0000 | 0.460354 | 1.0000 | 0.595031 | 0.0000 | DIFF_0.5 | 0.475444 | 0.384149 | 0.610168 | three | 1.0000 | 0.000000 | 0.500000 | 12114.000000 | 1023.000000 | 0.0000 | 0.0000 |
| 20 | 1.000000 | 0.9500 | 0.8500 | 0.293407 | 0.8500 | 0.434391 | 0.0000 | DIFF_0.3_MISSING | 0.291774 | 0.184102 | 0.365581 | three | 0.9500 | 0.058570 | 0.300000 | 10554.500000 | 1007.000000 | 0.0000 | 0.0000 |

**4. Verdict.** **calibration.** Expectation uses the contrast margin 0.160475. Recovery began at 0.3 log odds.

**5. Limit.** Constructed panels measure sensitivity only. Results depend on the design and simulation counts. Use the registered comparison only. Related rows share sources and cannot count as independent replications.

**6. Withholding and release.** Individual records, texts, identities and fitted personal weights stay with the source. All available group statistics are reportable under DC.

**7. Tables and code.** [TP185-cal-expect.json](../../../docs/exchange/r42/block-116/results/TP185-cal-expect.json) · [TOMPATHY_0.3_ENGINE_PACKET_2026-12-15.md](../../../TOMPATHY_0.3_ENGINE_PACKET_2026-12-15.md) · [w39_week42_r44_cal.py](../../../scripts/w39_week42_r44_cal.py) · [Report builder](../../../scripts/r48_reports.py)
