# R43-TP240-cal · Does the latent menu comparison pass all four controls?

**1. Question and prediction.** Does the latent menu comparison pass all four controls? With regularization, the held representation should retain more dimensions.

**2. Source and size.** Class P. Synthetic states and the Stanford CoAuthor transition counts. 100 made worlds of 6,061 menus. Hold out writer and task buckets together. The first two rows are random choices, first without and then with dynamics. Gains are nats per menu over the refitted position prior.

**3. Registered quantities.**

| Sharpness | R1 passes | L1 passes | L3 passes | R1 gain | L1 gain | L3 gain | Hidden recovered | L2 rank below L1 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| -1 | 0 | 2 | 1 | -0.004869162 | 0.003286691 | 0.002750318 | 20 | 0 |
| 0 | 0 | 2 | 1 | -0.006127843 | -0.001255772 | -0.002033897 | 20 | 0 |
| 0.125 | 3 | 3 | 4 | 0.01212279 | 0.006926899 | 0.01321166 | 20 | 0 |
| 0.5 | 19 | 6 | 20 | 0.2625458 | 0.03299905 | 0.223472 | 20 | 0 |
| 2 | 20 | 11 | 20 | 0.8907316 | 0.05630105 | 0.7601966 | 20 | 0 |

**4. Verdict.** **Calibration closed.** Six false calls among 120 null comparisons. Hidden-state recovery passed and L1 gain rose. The required rank ordering occurred in 0 of 20 strongest sets. No L1 level reached 16 passes. The seed gain was .00035 at one quarter and .00833 at full training size. Both branches close.

**5. Limit.** Constructed controls only. No inference on real menu choices. [LeJEPA v3](https://arxiv.org/html/2511.08544v3), §4.3. SIGReg at .05 with 32 random directions and 17 integration points. Gaussian and collapsed checks were 1.258 and 383.597.

**6. Withholding and release.** Individual records, texts, identities and fitted personal weights stay with the source. All available group statistics are reportable under DC.

**7. Tables and code.** [TP240-cal.json](../../../docs/exchange/r43/dec21a/results/TP240-cal.json) · [REGISTRATION.md](../../../docs/exchange/r43/dec21a/REGISTRATION.md) · [Report builder](../../../scripts/r48_reports.py)
