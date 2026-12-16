# R42-TP185-first-predict_conseq · Did writers report different levels of predictability across the three feelings?

**1. Question and prediction.** Did writers report different levels of predictability across the three feelings? Fit the registered within-writer ordinal comparison to the stored five-step rating. Sadness is the reference. Intervals use writer clusters. Shuffle counts cover the two reference coefficients only, over 200 shuffles.

**2. Source and size.** Class P. The recalled event panel contains 550 reports each of anger, fear and sadness. Each writer supplies their own rating. All 1,650 reports from 1,154 writers had ratings. 239 writers supplied 626 informative pairs. Spark took 0.01590 minutes.

**3. Registered quantities.**

| Comparison | Log odds | Standard error | Lower 95% | Upper 95% | Shuffle count |
| --- | --- | --- | --- | --- | --- |
| Anger versus sadness | -0.311621 | 0.228333 | -0.759146 | 0.135904 | 30 |
| Fear versus sadness | -0.563414 | 0.210124 | -0.975249 | -0.151579 | 1 |
| Anger versus fear | 0.251793 | 0.199986 | -0.140172 | 0.643758 | Not tested |

**4. Verdict.** **description.** Writers rated consequences less predictable in fear than in sadness. The anger comparisons both include zero.

**5. Limit.** Only writers with different ratings contribute pairs. This describes within-writer differences in the recorded answers. It cannot establish a cause or a channel decision. This first-source description remains separate from the second questionnaire and its calibrated comparisons.

**6. Withholding and release.** Individual records, texts, identities and fitted personal weights stay with the source. All available group statistics are reportable under DC.

**7. Tables and code.** [TP185-first-predict_conseq.json](../../../docs/exchange/r42/block-102/results/TP185-first-predict_conseq.json) · [TOMPATHY_0.3_ENGINE_PACKET_2026-12-15.md](../../../TOMPATHY_0.3_ENGINE_PACKET_2026-12-15.md) · [w39_week42_r44_pairs.py](../../../scripts/w39_week42_r44_pairs.py) · [R42-TP183-qualify-spark.md](../../../docs/exchange/r48/R42-TP183-qualify-spark.md) · [Report builder](../../../scripts/r48_reports.py)
