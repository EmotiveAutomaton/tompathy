# R42-TP210-rotated · Is the early versus late drop unusual for the trained need readings?

**1. Question and prediction.** Is the early versus late drop unusual for the trained need readings? Descriptive comparison. No new threshold.

**2. Source and size.** Class P. Blog Authorship Corpus, Schler et al. (2006). TP193-drift anchors the counts and observed gap. 852 writers and 138,829 openings or their matched simulated counts. 82.802 seconds.

**3. Registered quantities.**

| Reading | Observed | Rotation 2.5% | Median | 97.5% |
| --- | --- | --- | --- | --- |
| contact | -0.06655484 | -0.1225011 | -0.05107243 | 0.02159271 |
| order | -0.01596822 | -0.132515 | -0.05902392 | 0.01201649 |
| status | -0.08102014 | -0.139847 | -0.055157 | 0.02080166 |
| family | -0.1086839 | -0.1191004 | -0.0559633 | 0.0203612 |
| approval | -0.04965401 | -0.1254522 | -0.05898155 | 0.01185438 |
| curiosity | -0.07003713 | -0.1251131 | -0.05533852 | 0.002298455 |
| tranquility | -0.08853066 | -0.1224335 | -0.05527701 | 0.02854474 |
| competition | -0.04647221 | -0.1214985 | -0.05078288 | 0.01907415 |
| savings | -0.03215857 | -0.1123693 | -0.05253529 | 0.01834351 |
| indep | -0.03113677 | -0.1213782 | -0.05421156 | 0.01783725 |
| food | -0.05955236 | -0.1172965 | -0.04189454 | 0.02152733 |
| health | -0.01111633 | -0.1086686 | -0.04497505 | 0.02297697 |
| power | -0.01999439 | -0.1257715 | -0.05532131 | 0.01566564 |
| romance | -0.09426784 | -0.1059635 | -0.04435405 | 0.02742751 |
| honor | -0.02135337 | -0.1122887 | -0.04503736 | 0.03503071 |
| serenity | -0.05272574 | -0.1154441 | -0.046306 | 0.02894579 |
| idealism | -0.02738658 | -0.1236568 | -0.05072997 | 0.03201261 |
| rest | -0.004127358 | -0.120059 | -0.03456888 | 0.03488521 |
| acceptance | 0.01918166 | -0.08895936 | -0.01726077 | 0.05489284 |
| median | -0.04647221 | -0.07223963 | -0.04965088 | -0.03028584 |

**4. Verdict.** **description.** The observed median gap of −0.04647 lies inside the rotated band. The drop is not specific to trained need readings.

**5. Limit.** The signed gap is early versus late repeatability less alternating repeatability. Reader pleasantness can vary with topics. This comparison cannot isolate a change in a writer’s own feelings. Use the pinned TP193 reader prefix. Rebuild the 19 scores from cached vectors and verify the original gap to 1e−7. Replace the heads with 200 rotations. The final row uses the median over tags in each rotation.

**6. Withholding and release.** Individual records, texts, identities and fitted personal weights stay with the source. All available group statistics are reportable under DC.

**7. Tables and code.** [TP210-rotated.json](../../../docs/exchange/r42/block-123/results/TP210-rotated.json) · [TOMPATHY_0.3_ENGINE_PACKET_2026-12-18.md](../../../TOMPATHY_0.3_ENGINE_PACKET_2026-12-18.md) · [drift45A-plan.json](../../../docs/exchange/r42/block-123/drift45A-plan.json) · [w39_week42_cpu16.py](../../../scripts/w39_week42_cpu16.py) · [w39_week42_r45_b.py](../../../scripts/w39_week42_r45_b.py) · [w39_week42_r45_drift.py](../../../scripts/w39_week42_r45_drift.py) · [R42-TP193-drift.md](../../../docs/exchange/r48/R42-TP193-drift.md) · [Report builder](../../../scripts/r48_reports.py)
