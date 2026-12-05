# R41-TP159-TP141-support · Do trained tags outperform rotated tags on the same need-support comparisons?

**1. Question and prediction.** Do trained tags outperform rotated tags on the same need-support comparisons? Place each real gain against 200 joint rotations at each topic count.

**2. Source and size.** Class P. Foundational Tests of the Need-Support Model, one episode from each of 1,104 writers. 1,104 writers. Two sets of 200 rotations.

**3. Registered quantities.**

| Topics | Rating | Added block | Real gain | 2.5% rotated | 97.5% rotated | Position |
| --- | --- | --- | --- | --- | --- | --- |
| 8 | competence | topics_add | 0.01502 | -0.00523 | 0.07721 | inside |
| 8 | competence | extra_adds | 0.07347 | 0.02484 | 0.13067 | inside |
| 8 | relatedness | topics_add | 0.00882 | 0.01067 | 0.11961 | below |
| 8 | relatedness | extra_adds | 0.10376 | 0.02160 | 0.12566 | inside |
| 16 | competence | topics_add | 0.05408 | 0.03181 | 0.13850 | inside |
| 16 | competence | extra_adds | 0.03480 | 0.00374 | 0.08708 | inside |
| 16 | relatedness | topics_add | 0.01292 | 0.02027 | 0.13492 | below |
| 16 | relatedness | extra_adds | 0.07709 | 0.01827 | 0.09813 | inside |

**4. Verdict.** **no tag gain above its rotated band.** All four gains from adding tags lie inside their corresponding rotation bands.

**5. Limit.** These bands measure what other directions of the same text representation can predict. Schwartz et al. (2013) used open-vocabulary topics to predict traits. The present target is self-rated need satisfaction.

**6. Withholding and release.** Individual records, texts, identities and fitted personal weights stay with the source. All available group statistics are reportable under DC.

**7. Tables and code.** [TP159-TP141-support.json](../../../docs/exchange/r41/block-08/results/TP159-TP141-support.json) · [w39_week41_topics.py](../../../scripts/w39_week41_topics.py) · [Report builder](../../../scripts/r48_reports.py)
