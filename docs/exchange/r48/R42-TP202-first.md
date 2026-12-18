# R42-TP202-first · Does the contrast rank intensity on the previously seen panel?

**1. Question and prediction.** Does the contrast rank intensity on the previously seen panel? Descriptive comparison. No new threshold.

**2. Source and size.** Class P. enVENT recalled events, TP188 and Q21. Observed fitting source. 6,600 events by 2,379 writers. 28.471 seconds.

**3. Registered quantities.**

| Feeling | Channel | N | Step | Gain | 2.5% | 97.5% | Above band | Direction | 2.5% link | 97.5% link |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| anger | RAGE | 550 | contrast | 0.0273659 | -0.04081536 | 0.09966726 | False | 0.07049041 | -0.01446718 | 0.1570638 |
| anger | RAGE | 550 | own | 0.0728363 | -0.001955139 | 0.1528918 | unavailable | 0.125015 | 0.04069701 | 0.2093047 |
| anger | RAGE | 550 | rest_after_own | 0.1073051 | 0.02964903 | 0.1812906 | unavailable | -0.1631142 | -0.2432091 | -0.08307056 |
| fear | FEAR | 550 | contrast | 0.01857573 | -0.009056569 | 0.04691188 | False | -0.07270895 | -0.1519302 | 0.01059173 |
| fear | FEAR | 550 | own | 0.01049406 | -0.01031002 | 0.03225036 | unavailable | -0.03431653 | -0.1108854 | 0.05363453 |
| fear | FEAR | 550 | rest_after_own | 0.0189941 | -0.01979909 | 0.05978886 | unavailable | -0.09510386 | -0.1764241 | -0.01322323 |
| sadness | SADNESS | 550 | contrast | 0.1377348 | 0.04704428 | 0.2276865 | True | 0.1620376 | 0.08341793 | 0.243462 |
| sadness | SADNESS | 550 | own | 0.1470489 | 0.05564431 | 0.2362117 | unavailable | 0.1749777 | 0.09715413 | 0.2558708 |
| sadness | SADNESS | 550 | rest_after_own | 0.01862732 | -0.0165238 | 0.05473226 | unavailable | -0.06789811 | -0.1512615 | 0.0185616 |
| pride | PRIDE | 550 | contrast | 0.08027774 | 0.011569 | 0.1467534 | False | -0.07929327 | -0.1616804 | 0.003472859 |
| pride | PRIDE | 550 | own | 0.05643552 | -0.003031822 | 0.1132713 | unavailable | -0.06215125 | -0.1443797 | 0.01900728 |
| pride | PRIDE | 550 | rest_after_own | 0.05671438 | 0.0001395897 | 0.1146977 | unavailable | -0.1282318 | -0.2145897 | -0.03841133 |
| disgust | DISGUST | 550 | contrast | -0.01062491 | -0.03606767 | 0.01115765 | False | -0.1028801 | -0.1871397 | -0.01461968 |
| disgust | DISGUST | 550 | own | -0.01642833 | -0.04070472 | 0.004039658 | unavailable | -0.08721886 | -0.1705585 | 0.001121185 |
| disgust | DISGUST | 550 | rest_after_own | -0.001383339 | -0.03278922 | 0.02987088 | unavailable | -0.02331944 | -0.1050364 | 0.05685393 |

**4. Verdict.** **description.** Sadness alone cleared the rotation band for the contrast. Its point gain was 0.1377.

**5. Limit.** Existing ratings informed this comparison. Nothing on this panel confirms the new contrast. Five varying own channels. Five writer folds, 2,000 writer draws, 200 rotations and 200 shuffles. Direction is the partial rank link adjusting for log words. The rest link holds length only. Its gain also holds the own reading. Standardise over the panel. The constant SHAME column contributes zero as a competitor while the remaining weights stay at minus one ninth.

**6. Withholding and release.** Individual records, texts, identities and fitted personal weights stay with the source. All available group statistics are reportable under DC.

**7. Tables and code.** [TP202-first.json](../../../docs/exchange/r42/block-123/results/TP202-first.json) · [TOMPATHY_0.3_ENGINE_PACKET_2026-12-18.md](../../../TOMPATHY_0.3_ENGINE_PACKET_2026-12-18.md) · [first45A-plan.json](../../../docs/exchange/r42/block-123/first45A-plan.json) · [w39_week42_cpu16.py](../../../scripts/w39_week42_cpu16.py) · [w39_week42_r45_b.py](../../../scripts/w39_week42_r45_b.py) · [w39_week42_r45_heads.py](../../../scripts/w39_week42_r45_heads.py) · [w39_week42_r45_first.py](../../../scripts/w39_week42_r45_first.py) · [w39_week42_r45_panel.py](../../../scripts/w39_week42_r45_panel.py) · [w39_week42_r45_calls.py](../../../scripts/w39_week42_r45_calls.py) · [Report builder](../../../scripts/r48_reports.py)
