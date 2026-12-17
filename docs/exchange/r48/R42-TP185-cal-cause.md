# R42-TP185-cal-cause · Which planted differences did the comparison recover?

**1. Question and prediction.** Which planted differences did the comparison recover? Read the margin from the null cells and require recovery in four out of five simulations.

**2. Source and size.** Class P. Simulated panels using the registered sample settings. Workstation time 2.021815 minutes. 8 simulation cells.

**3. Registered quantities.**

| N_REP | a_sd | above | amf_above | amf_med | amf_met | amf_p95 | below | cell | est_med | est_p05 | est_p95 | form | met | missing | mu_anger | pairs_med | people_med | shuffled_out | void |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 20 | 1.000000 | 0.0000 | 0.1000 | 0.011939 | 0.0500 | 0.219989 | 0.0000 | NOTHING | -0.003051 | -0.116534 | 0.101167 | two | 0.0000 | 0.000000 | 0.000000 | 9477.000000 | 972.000000 | 1.0000 | 0.0000 |
| 20 | 2.000000 | 0.0000 | 0.0000 | 0.005009 | 0.0000 | 0.193357 | 0.0000 | PERSON | 0.000301 | -0.135213 | 0.166665 | two | 0.0000 | 0.000000 | 0.000000 | 6963.000000 | 763.500000 | 1.0000 | 0.0000 |
| 20 | 1.000000 | 0.0500 | 0.0500 | 0.003838 | 0.0500 | 0.176219 | 0.0000 | MISSING | -0.035482 | -0.191629 | 0.205614 | two | 0.0500 | 0.131359 | 0.000000 | 7092.000000 | 926.500000 | 0.9500 | 0.0000 |
| 20 | 1.000000 | 0.2500 | 0.1000 | 0.096771 | 0.0500 | 0.201764 | 0.0000 | DIFF_0.1 | 0.097173 | 0.010780 | 0.261466 | two | 0.1500 | 0.000000 | 0.100000 | 9446.000000 | 972.000000 | 0.7500 | 0.0000 |
| 20 | 1.000000 | 0.4500 | 0.6000 | 0.192242 | 0.3500 | 0.317653 | 0.0000 | DIFF_0.2 | 0.174754 | 0.087083 | 0.284842 | two | 0.4500 | 0.000000 | 0.200000 | 9495.000000 | 972.000000 | 0.4000 | 0.0000 |
| 20 | 1.000000 | 0.8000 | 0.9000 | 0.286471 | 0.7500 | 0.474745 | 0.0000 | DIFF_0.3 | 0.267757 | 0.149902 | 0.465825 | two | 0.7500 | 0.000000 | 0.300000 | 9531.000000 | 975.000000 | 0.2000 | 0.0000 |
| 20 | 1.000000 | 1.0000 | 1.0000 | 0.456814 | 1.0000 | 0.607266 | 0.0000 | DIFF_0.5 | 0.460055 | 0.334506 | 0.604607 | two | 1.0000 | 0.000000 | 0.500000 | 9552.000000 | 975.500000 | 0.0000 | 0.0000 |
| 20 | 1.000000 | 0.9000 | 0.8000 | 0.288448 | 0.7500 | 0.451266 | 0.0000 | DIFF_0.3_MISSING | 0.292044 | 0.181820 | 0.434232 | two | 0.8500 | 0.131359 | 0.300000 | 7126.000000 | 931.500000 | 0.1000 | 0.0000 |

**4. Verdict.** **calibration.** Cause uses margins 0.205614 and 0.219989. Both recovered at 0.5 log odds.

**5. Limit.** Constructed panels measure sensitivity only. Results depend on the design and simulation counts. Use the registered comparison only. Related rows share sources and cannot count as independent replications.

**6. Withholding and release.** Individual records, texts, identities and fitted personal weights stay with the source. All available group statistics are reportable under DC.

**7. Tables and code.** [TP185-cal-cause.json](../../../docs/exchange/r42/block-116/results/TP185-cal-cause.json) · [TOMPATHY_0.3_ENGINE_PACKET_2026-12-15.md](../../../TOMPATHY_0.3_ENGINE_PACKET_2026-12-15.md) · [w39_week42_r44_cal.py](../../../scripts/w39_week42_r44_cal.py) · [Report builder](../../../scripts/r48_reports.py)
