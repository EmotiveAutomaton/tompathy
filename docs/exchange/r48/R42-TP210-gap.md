# R42-TP210-gap · Does the drop increase with the time separating the halves?

**1. Question and prediction.** Does the drop increase with the time separating the halves? Descriptive comparison. No new threshold.

**2. Source and size.** Class P. Blog Authorship Corpus, Schler et al. (2006). TP193-drift anchors the counts and observed gap. 852 writers and 138,829 openings or their matched simulated counts. 7.854 seconds.

**3. Registered quantities.**

| Days min | Days max | Writers | Median | contact | order | status | family | approval | curiosity | tranquility | competition | savings | indep | food | health | power | romance | honor | serenity | idealism | rest | acceptance |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 0 | 70.5 | 284 | -0.03261249 | -0.120682 | 0.04685034 | -0.1999989 | -0.03261249 | -0.1033156 | -0.1205833 | -0.00438505 | -0.1215691 | 0.002437518 | -0.0162792 | -0.1053458 | 0.02272913 | -0.1138403 | -0.1477179 | 0.01968333 | -0.08182664 | -0.01647977 | -0.01908253 | 0.04898806 |
| 70.5 | 153.5 | 284 | -0.006591959 | -0.01271646 | -0.01276813 | 0.07874056 | -0.1112802 | -0.006591959 | 0.02886385 | -0.06788435 | 0.03245372 | -0.08034063 | -0.0009945794 | -0.03663157 | 0.02071713 | 0.03557562 | -0.1290064 | -0.03383642 | -0.03741321 | -0.001380429 | 0.002287138 | 0.01140267 |
| 154 | 1052 | 284 | -0.04657774 | -0.06093921 | -0.06879207 | -0.09746469 | -0.1758756 | -0.03874481 | -0.1037178 | -0.1848038 | -0.04657774 | -0.01037976 | -0.075434 | -0.03827986 | -0.08396262 | 0.03624797 | 0.03105138 | -0.045663 | -0.03475058 | -0.0673677 | 0.003746146 | -0.005466378 |

**4. Verdict.** **description.** Median gaps of −0.03261, −0.00659 and −0.04658 do not change monotonically across the three groups.

**5. Limit.** The signed gap is early versus late repeatability less alternating repeatability. Reader pleasantness can vary with topics. This comparison cannot isolate a change in a writer’s own feelings. Within each writer subtract the median day of earlier openings from the median day of later openings. Sort on this distance and take three equal groups with stable ties. Reconstruct the TP193 reference to 1e−7 before splitting.

**6. Withholding and release.** Individual records, texts, identities and fitted personal weights stay with the source. All available group statistics are reportable under DC.

**7. Tables and code.** [TP210-gap.json](../../../docs/exchange/r42/block-123/results/TP210-gap.json) · [TOMPATHY_0.3_ENGINE_PACKET_2026-12-18.md](../../../TOMPATHY_0.3_ENGINE_PACKET_2026-12-18.md) · [drift45A-plan.json](../../../docs/exchange/r42/block-123/drift45A-plan.json) · [w39_week42_cpu16.py](../../../scripts/w39_week42_cpu16.py) · [w39_week42_r45_b.py](../../../scripts/w39_week42_r45_b.py) · [w39_week42_r45_drift.py](../../../scripts/w39_week42_r45_drift.py) · [R42-TP193-drift.md](../../../docs/exchange/r48/R42-TP193-drift.md) · [Report builder](../../../scripts/r48_reports.py)
