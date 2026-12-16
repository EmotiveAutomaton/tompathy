# R42-TP193-early-late-rot · Does the time split also reduce skill along randomly rotated directions?

**1. Question and prediction.** Does the time split also reduce skill along randomly rotated directions? Recover each original alternating band, reproduce all 20 first-direction estimates and fit the same 200 rotated heads on earlier and later halves. Subtract within each direction before taking quantiles. The ten-rotation pilot stops above twelve projected hours.

**2. Source and size.** Class P. Blog Authorship Corpus. Only the 388 writers on the original signed roster enter this comparison. Ten rotations took 29.979 seconds, projecting 0.1665 hours. All 200 directions and 4,000 paired cells completed in 6.5264 minutes of calculation, 6.6019 minutes elapsed.

**3. Registered quantities.**

| Channel | Fit | Observed change | Rotation 2.5% | Median | 97.5% |
| --- | --- | --- | --- | --- | --- |
| CARE | plain | -0.0003498941 | -0.003374797 | -0.0004461928 | 0.002076925 |
| CARE | topics | -0.0002470689 | -0.00260009 | -0.0003919862 | 0.001601335 |
| DISGUST | plain | -0.0005110542 | -0.003502053 | -0.0004511856 | 0.001733844 |
| DISGUST | topics | -0.0007711406 | -0.002909295 | -0.0004239759 | 0.001678651 |
| FEAR | plain | -0.00383216 | -0.003114077 | -0.0003896599 | 0.00180461 |
| FEAR | topics | -0.002815504 | -0.00290664 | -0.000382134 | 0.001540776 |
| LUST | plain | 0.0009661848 | -0.002943423 | -0.0005457977 | 0.001663483 |
| LUST | topics | 0.0006736331 | -0.00232164 | -0.0002866133 | 0.00171266 |
| PLAY | plain | -0.000268353 | -0.002925481 | -0.0004313264 | 0.001543329 |
| PLAY | topics | -0.0007322052 | -0.002288019 | -0.0004686921 | 0.001381884 |
| PRIDE | plain | -0.0001091127 | -0.002903097 | -0.000476032 | 0.001941815 |
| PRIDE | topics | -0.001143487 | -0.002577775 | -0.0002507567 | 0.001466943 |
| RAGE | plain | -0.001976927 | -0.003284978 | -0.0004053935 | 0.001602924 |
| RAGE | topics | -0.0008130912 | -0.002763124 | -0.0003517303 | 0.001289145 |
| SADNESS | plain | -0.002783795 | -0.003408962 | -0.0004277208 | 0.001858898 |
| SADNESS | topics | -0.002358427 | -0.002816326 | -0.0004271304 | 0.001806419 |
| SEEKING | plain | 0.001150947 | -0.003050774 | -0.000519928 | 0.001645634 |
| SEEKING | topics | 8.135357e-05 | -0.002162598 | -0.0003416932 | 0.001345757 |
| SHAME | plain | 0.0005050283 | -0.003188767 | -0.0004873324 | 0.001988816 |
| SHAME | topics | -9.772201e-05 | -0.002694425 | -0.0003447246 | 0.001685425 |

**4. Verdict.** **description.** Only plain FEAR fell outside its paired rotation band, at −.003832 against a lower endpoint of −.003114. With topics included, its change lay inside the band.

**5. Limit.** These are empirical bands over directions, distinct from writer intervals. One comparison out of twenty is descriptive. PRIDE is derived. No writer’s own mood rating was used. The time comparison had four intervals below zero on this roster. The matched directions help assess how specific those changes are.

**6. Withholding and release.** Individual records, texts, identities and fitted personal weights stay with the source. All available group statistics are reportable under DC.

**7. Tables and code.** [TP193-early-late-rot.json](../../../docs/exchange/r42/block-98/results/TP193-early-late-rot.json) · [TOMPATHY_0.3_ENGINE_PACKET_2026-12-15.md](../../../TOMPATHY_0.3_ENGINE_PACKET_2026-12-15.md) · [TOMPATHY_0.3_ENGINE_ADDENDUM_2026-12-15_B.md](../../../TOMPATHY_0.3_ENGINE_ADDENDUM_2026-12-15_B.md) · [w39_week42_r44_chronology.py](../../../scripts/w39_week42_r44_chronology.py) · [R42-TP193-early-late.md](../../../docs/exchange/r48/R42-TP193-early-late.md) · [R40-TP120-rotated.md](../../../docs/exchange/r48/R40-TP120-rotated.md) · [TP193-early-late-rot-directions.csv](../../../docs/exchange/r42/block-98/tables/TP193-early-late-rot-directions.csv) · [Report builder](../../../scripts/r48_reports.py)
