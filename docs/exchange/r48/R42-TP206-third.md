# R42-TP206-third · Does a third dimension improve predictions of coping codes for held-out people?

**1. Question and prediction.** Does a third dimension improve predictions of coping codes for held-out people? A third dimension might recover some of the direct table advantage seen in TP206-held.

**2. Source and size.** Class P. ISEAR coping codes and the six non-joy feelings used in TP206-held. 6,343 answers from 1,096 people. Five person-disjoint folds. 0.320 seconds.

**3. Registered quantities.**

| Test set | People | Answers | Rank 2 loss | Rank 3 loss | Table loss | 2 minus 3 | 3 minus table |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Pooled | 1096 | 6343 | 1.521927 | 1.516689 | 1.516805 | 0.005238092 | -0.0001166259 |
| Fold 1 | 220 | 1288 | 1.519408 | 1.519523 | 1.519131 | -0.0001155762 | 0.0003924779 |
| Fold 2 | 219 | 1255 | 1.529263 | 1.525917 | 1.525758 | 0.003346544 | 0.0001590326 |
| Fold 3 | 219 | 1270 | 1.528562 | 1.524701 | 1.5254 | 0.003861226 | -0.0006994898 |
| Fold 4 | 219 | 1256 | 1.514217 | 1.506559 | 1.506792 | 0.007658645 | -0.0002334298 |
| Fold 5 | 219 | 1274 | 1.518232 | 1.506732 | 1.506938 | 0.01150012 | -0.0002066841 |

**4. Verdict.** **exploratory.** Rank three saved .005238 nats per answer over rank two [.002674, .007799], improving in four folds. Rank three minus table was −.000117 [−.000527, .000303]. The comparison with the table was unresolved.

**5. Limit.** Intervals condition on the forecasts from one population. The table comparison cannot establish equivalence. Predictive dimension does not count psychological mechanisms. Order people by the registered SHA-256 rule and assign round-robin. Fit on the other four folds. Add .5 to each direct table cell. Loss is mean negative log probability per answer. Positive differences favour the next model. Draw 2,000 paired person samples within folds with seed 2063 for pooled 95% percentile intervals.

**6. Withholding and release.** Individual records, texts, identities and fitted personal weights stay with the source. All available group statistics are reportable under DC.

**7. Tables and code.** [TP206-third.json](../../../docs/exchange/r42/block-134/results/TP206-third.json) · [TOMPATHY_0.3_ENGINE_PACKET_2026-12-18.md](../../../TOMPATHY_0.3_ENGINE_PACKET_2026-12-18.md) · [EXPLORATORY.md](../../../docs/exchange/r42/block-134/EXPLORATORY.md) · [w39_week42_r45_sensitivity.py](../../../scripts/w39_week42_r45_sensitivity.py) · [test_w39_week42_r45_sensitivity.py](../../../scripts/test_w39_week42_r45_sensitivity.py) · [w39_week42_r45_followup.py](../../../scripts/w39_week42_r45_followup.py) · [R42-TP206-held.md](../../../docs/exchange/r48/R42-TP206-held.md) · [w39_week42_r45_b.py](../../../scripts/w39_week42_r45_b.py) · [Report builder](../../../scripts/r48_reports.py)
