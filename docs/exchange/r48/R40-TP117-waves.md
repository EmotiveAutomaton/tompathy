# R40-TP117-waves · Does a writer’s topic mix predict her own ratings?

**1. Question and prediction.** Does a writer’s topic mix predict her own ratings? Topic mix predicts writer ratings above shuffled writers.

**2. Source and size.** Class P. real-world-worry-waves 1,152 writers, 7,299 texts.

**3. Registered quantities.**

The worry positive control gave 0.514 [0.493, 0.534] against .514 [.493, .534].

At 16 topics, the topic mix met 18 of 21 rating comparisons. The largest held-out correlation was 0.294 for worry, 95% interval [0.241, 0.345], shuffled-writer band [-0.079, 0.062].

| Fit | Verdicts met / tried | Smallest topic or reason |
| --- | --- | --- |
| both-k16-adjusted | 18 / 21 | 151.0 |
| both-k16-unadjusted | 21 / 21 | 169.0 |
| both-k32-adjusted | 19 / 21 | 33.0 |
| both-k32-unadjusted | 20 / 21 | 29.0 |
| both-k8-adjusted | 19 / 21 | 361.0 |
| both-k8-unadjusted | 18 / 21 | 276.0 |

**4. Verdict.** **see registered cells.** At 16 topics, the topic mix met 18 of 21 rating comparisons. The largest held-out correlation was 0.294 for worry, 95% interval [0.241, 0.345], shuffled-writer band [-0.079, 0.062].

**5. Limit.** A small number of texts gives a coarse topic mix. The topics are regions in a frozen vector space.

**6. Withholding and release.** Individual records, texts, identities and fitted personal weights stay with the source. All available group statistics are reportable under DC.

**7. Tables and code.** [TP117-waves.json](../../../docs/exchange/r40/block-03/results/TP117-waves.json) · [w39_leg40.py](../../../scripts/w39_leg40.py) · [w39_leg40_topics.py](../../../scripts/w39_leg40_topics.py) · [Report builder](../../../scripts/r48_reports.py)
