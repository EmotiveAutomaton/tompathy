# R42-TP185-cal-coping · How large a difference can the coping comparison reliably detect?

**1. Question and prediction.** How large a difference can the coping comparison reliably detect? Calibrate the label margin and the smallest reliably recovered difference at the observed missing fraction.

**2. Source and size.** Class P. Constructed panels at the second recalled-event source’s design. 1,096 respondents, 20 panels for each of 16 settings. 2.193 minutes.

**3. Registered quantities.**

| Form | Cell | Panels | Median | 5th percentile | 95th percentile | Met fraction | Void |
| --- | --- | --- | --- | --- | --- | --- | --- |
| two | NOTHING | 20 | -0.014052 | -0.196661 | 0.107761 | 0.0000 | 0.0000 |
| three | NOTHING | 20 | -0.011182 | -0.120903 | 0.082566 | 0.0000 | 0.0000 |
| two | PERSON | 20 | 0.023388 | -0.116441 | 0.185027 | 0.0000 | 0.0000 |
| three | PERSON | 20 | -0.002056 | -0.158160 | 0.123970 | 0.0000 | 0.0000 |
| two | MISSING | 20 | -0.052771 | -0.127775 | 0.138782 | 0.0000 | 0.0000 |
| three | MISSING | 20 | -0.038579 | -0.088903 | 0.164843 | 0.0000 | 0.0000 |
| two | DIFF_0.1 | 20 | 0.060752 | -0.019191 | 0.252159 | 0.1000 | 0.0000 |
| three | DIFF_0.1 | 20 | 0.074900 | 0.008132 | 0.177721 | 0.0500 | 0.0000 |
| two | DIFF_0.2 | 20 | 0.212173 | 0.080357 | 0.341561 | 0.4000 | 0.0000 |
| three | DIFF_0.2 | 20 | 0.194689 | 0.086784 | 0.323537 | 0.5500 | 0.0000 |
| two | DIFF_0.3 | 20 | 0.284981 | 0.141416 | 0.434965 | 0.7500 | 0.0000 |
| three | DIFF_0.3 | 20 | 0.290009 | 0.188849 | 0.443705 | 1.0000 | 0.0000 |
| two | DIFF_0.5 | 20 | 0.495639 | 0.356388 | 0.614226 | 1.0000 | 0.0000 |
| three | DIFF_0.5 | 20 | 0.475444 | 0.384149 | 0.610168 | 1.0000 | 0.0000 |
| two | DIFF_0.3_MISSING | 20 | 0.244570 | 0.152294 | 0.355661 | 0.7000 | 0.0000 |
| three | DIFF_0.3_MISSING | 20 | 0.279215 | 0.192468 | 0.362968 | 0.9500 | 0.0000 |

**4. Verdict.** **calibration.** The binary label margin is 0.185027. The smallest reliably recovered planted difference was 0.5 in log odds.

**5. Limit.** These panels calibrate the method. They cannot establish what the codes mean or how anyone responded. The earlier binding counted 870 of 1,054 valid joy reports in codes 4 and 5, satisfying the two-thirds rule in amendment IE.

**6. Withholding and release.** Individual records, texts, identities and fitted personal weights stay with the source. All available group statistics are reportable under DC.

**7. Tables and code.** [TP185-cal-coping.json](../../../docs/exchange/r42/block-114/results/TP185-cal-coping.json) · [TOMPATHY_0.3_ENGINE_PACKET_2026-12-15.md](../../../TOMPATHY_0.3_ENGINE_PACKET_2026-12-15.md) · [TOMPATHY_0.3_ENGINE_ADDENDUM_2026-12-15_B.md](../../../TOMPATHY_0.3_ENGINE_ADDENDUM_2026-12-15_B.md) · [w39_week42_r44_pairs.py](../../../scripts/w39_week42_r44_pairs.py) · [R42-TP185-coping-table.md](../../../docs/exchange/r48/R42-TP185-coping-table.md) · [Report builder](../../../scripts/r48_reports.py)
