# R41-TP158-TP139-stories · How often can five simulated trait–need pairs be detected at the source’s size?

**1. Question and prediction.** How often can five simulated trait–need pairs be detected at the source’s size? Use the bundle’s original open-source worlds, two routes and five trials per condition.

**2. Source and size.** Class P. Constructed trait, need and topic data. 2,581 simulated writers × 10 texts, using a source with 24,563 texts. Zero human measurements in the simulation.

**3. Registered quantities.**

| World | Planted correlation | Reliability | Route | Pair pass fraction | Diagonal pass fraction | Assignment pass fraction | Median diagonal contrast | Diagonal shuffle passes | Shuffles |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| DIAG | 0.05 | 0.3 | topic | 0.0800 | 0.2000 | 1.0000 | 0.0157 | 0 | 100 |
| DIAG | 0.05 | 0.3 | direct | 0.0400 | 0.2000 | 0.8000 | 0.0095 | 0 | 100 |
| DIAG | 0.1 | 0.3 | topic | 0.4400 | 0.8000 | 1.0000 | 0.0352 | 0 | 100 |
| DIAG | 0.1 | 0.3 | direct | 0.2400 | 0.8000 | 1.0000 | 0.0378 | 0 | 100 |
| DIAG | 0.15 | 0.3 | topic | 0.8800 | 1.0000 | 1.0000 | 0.0610 | 0 | 100 |
| DIAG | 0.15 | 0.3 | direct | 0.6000 | 1.0000 | 1.0000 | 0.0481 | 0 | 100 |
| DIAG | 0.25 | 0.3 | topic | 1.0000 | 1.0000 | 1.0000 | 0.1118 | 0 | 100 |
| DIAG | 0.25 | 0.3 | direct | 1.0000 | 1.0000 | 1.0000 | 0.0999 | 0 | 100 |
| SHIFT | 0.25 | 0.3 | topic | 0.0000 | 0.0000 | 0.0000 | -0.0525 | 0 | 100 |
| SHIFT | 0.25 | 0.3 | direct | 0.0000 | 0.0000 | 0.0000 | -0.0442 | 0 | 100 |
| NONE | 0 | 0.3 | topic | 0.0000 | 0.0000 | 0.0000 | -0.0175 | 0 | 100 |
| NONE | 0 | 0.3 | direct | 0.0000 | 0.0000 | 0.0000 | -0.0241 | 0 | 100 |
| DIAG | 0.25 | 0.1 | topic | 1.0000 | 1.0000 | 1.0000 | 0.1047 | 0 | 100 |
| DIAG | 0.25 | 0.1 | direct | 0.7600 | 1.0000 | 1.0000 | 0.0543 | 0 | 100 |
| NONE | 0 | 0.1 | topic | 0.0000 | 0.0000 | 0.0000 | -0.0132 | 0 | 100 |
| NONE | 0 | 0.1 | direct | 0.0000 | 0.0000 | 0.0000 | -0.0252 | 0 | 100 |

**4. Verdict.** **constructed calibration.** The direct diagonal passed in 5/5 worlds with a .25 planted correlation and reliability .3.

**5. Limit.** The supplied open EVENTS branch keeps its cells, original cell indices, five replications, seed rule, two routes, five synthetic traits and verdict rules. Only writer count and rounded mean texts per writer change. A single observed trait cannot verify a five-trait pairing. Dörendahl, Greiff and Niepel (2021) used questionnaires to assess relations between traits and motives.

**6. Withholding and release.** Individual records, texts, identities and fitted personal weights stay with the source. All available group statistics are reportable under DC.

**7. Tables and code.** [TP158-TP139-stories.json](../../../docs/exchange/r41/block-22/results/TP158-TP139-stories.json) · [w39_week41_trait_world.py](../../../scripts/w39_week41_trait_world.py) · [Report builder](../../../scripts/r48_reports.py)
