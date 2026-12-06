# R41-TP158-TP139-negotiation · How often does the operator detect five planted pairings at the negotiation source dimensions?

**1. Question and prediction.** How often does the operator detect five planted pairings at the negotiation source dimensions? Use both routes with five trials in each of eight constructed conditions.

**2. Source and size.** Class P. Constructed traits and need marks. 40 simulated datasets, each shaped to 2,060 dialogue roles with six texts apiece.

**3. Registered quantities.**

| World | Planted correlation | Reliability | Route | Pair pass fraction | Diagonal pass fraction | Assignment pass fraction | Median contrast | Diagonal shuffle passes | Shuffles |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| DIAG | 0.05 | 0.3 | topic | 0.0400 | 0.0000 | 1.0000 | 0.0112 | 0 | 100 |
| DIAG | 0.05 | 0.3 | direct | 0.0400 | 0.0000 | 0.6000 | 0.0046 | 0 | 100 |
| DIAG | 0.1 | 0.3 | topic | 0.2000 | 0.8000 | 1.0000 | 0.0294 | 0 | 100 |
| DIAG | 0.1 | 0.3 | direct | 0.0400 | 0.2000 | 0.8000 | 0.0203 | 0 | 100 |
| DIAG | 0.15 | 0.3 | topic | 0.6000 | 1.0000 | 1.0000 | 0.0545 | 0 | 100 |
| DIAG | 0.15 | 0.3 | direct | 0.3600 | 1.0000 | 1.0000 | 0.0461 | 0 | 100 |
| DIAG | 0.25 | 0.3 | topic | 0.9600 | 1.0000 | 1.0000 | 0.0913 | 0 | 100 |
| DIAG | 0.25 | 0.3 | direct | 0.8800 | 1.0000 | 1.0000 | 0.0823 | 0 | 100 |
| SHIFT | 0.25 | 0.3 | topic | 0.0000 | 0.0000 | 0.0000 | -0.0458 | 0 | 100 |
| SHIFT | 0.25 | 0.3 | direct | 0.0000 | 0.0000 | 0.0000 | -0.0305 | 0 | 100 |
| NONE | 0 | 0.3 | topic | 0.0000 | 0.0000 | 0.0000 | -0.0236 | 0 | 100 |
| NONE | 0 | 0.3 | direct | 0.0000 | 0.0000 | 0.0000 | -0.0269 | 0 | 100 |
| DIAG | 0.25 | 0.1 | topic | 0.9200 | 1.0000 | 1.0000 | 0.0926 | 0 | 100 |
| DIAG | 0.25 | 0.1 | direct | 0.3200 | 1.0000 | 1.0000 | 0.0459 | 0 | 100 |
| NONE | 0 | 0.1 | topic | 0.0400 | 0.0000 | 0.2000 | -0.0253 | 0 | 100 |
| NONE | 0 | 0.1 | direct | 0.0000 | 0.0000 | 0.0000 | -0.0216 | 0 | 100 |

**4. Verdict.** **constructed calibration.** Both routes are reported for all 40 simulated datasets.

**5. Limit.** The supplied open EVENTS branch keeps its cells, original cell indices, five replications, seed rule, two routes, five synthetic traits and verdict rules. Only writer count and rounded mean texts per writer change. The negotiation sample counts dialogue roles and can include a person more than once. Compare the calibration with the descriptive CaSiNo table.

**6. Withholding and release.** Individual records, texts, identities and fitted personal weights stay with the source. All available group statistics are reportable under DC.

**7. Tables and code.** [TP158-TP139-negotiation.json](../../../docs/exchange/r41/block-44/results/TP158-TP139-negotiation.json) · [w39_week41_trait_world.py](../../../scripts/w39_week41_trait_world.py) · [Report builder](../../../scripts/r48_reports.py)
