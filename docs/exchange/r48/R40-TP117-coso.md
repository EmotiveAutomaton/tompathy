# R40-TP117-coso · Does a writer’s topic mix predict her own ratings?

**1. Question and prediction.** Does a writer’s topic mix predict her own ratings? Topic mix predicts writer ratings above shuffled writers.

**2. Source and size.** Class P. cosowell-release-2 1,506 writers, 8,832 texts.

**3. Registered quantities.**

The worry positive control gave 0.514 [0.493, 0.534] against .514 [.493, .534].

At 16 topics, the topic mix met 2 of 3 rating comparisons. The largest held-out correlation was 0.156 for network, 95% interval [0.103, 0.213], shuffled-writer band [-0.072, 0.056].

| Fit | Verdicts met / tried | Smallest topic or reason |
| --- | --- | --- |
| both-k16-adjusted | 2 / 3 | 227.0 |
| both-k32-adjusted | 1 / 3 | 85.0 |
| both-k8-adjusted | 3 / 3 | 556.0 |

**4. Verdict.** **see registered cells.** At 16 topics, the topic mix met 2 of 3 rating comparisons. The largest held-out correlation was 0.156 for network, 95% interval [0.103, 0.213], shuffled-writer band [-0.072, 0.056].

**5. Limit.** A small number of texts gives a coarse topic mix. The topics are regions in a frozen vector space.

**6. Withholding and release.** Individual records, texts, identities and fitted personal weights stay with the source. All available group statistics are reportable under DC.

**7. Tables and code.** [TP117-coso.json](../../../docs/exchange/r40/block-04/results/TP117-coso.json) · [w39_leg40.py](../../../scripts/w39_leg40.py) · [w39_leg40_topics.py](../../../scripts/w39_leg40_topics.py) · [Report builder](../../../scripts/r48_reports.py)
