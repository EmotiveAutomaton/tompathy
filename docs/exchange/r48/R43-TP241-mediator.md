# R43-TP241-mediator · Would a split based on the two forecasts improve joint points?

**1. Question and prediction.** Would a split based on the two forecasts improve joint points? Descriptive. No registered decision.

**2. Source and size.** Class P. CaSiNo, Chawla and colleagues, CC BY 4.0. Only the annotated subset and its Q62 turn vectors. 396 dialogues, 792 roles. Five folds keep partners together. Intervals use 2,000 paired whole-dialogue draws on fixed predictions.

**3. Registered quantities.**

| Cut | All joint | All lower | Agreed joint | Agreed lower | Joint minus 36 on agreements | Joint minus actual | Lower minus actual |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 2 | 36.6768 [36.3812, 36.9520] | 16.5025 [16.3055, 16.6970] | 36.6864 [36.4010, 36.9743] | 16.4987 [16.3008, 16.6941] | 0.6864 [0.4010, 0.9743] | -1.2442 [-1.5450, -0.9460] | -0.3393 [-0.6118, -0.0616] |
| 4 | 36.9192 [36.6364, 37.2020] | 16.8308 [16.6465, 17.0126] | 36.9229 [36.6427, 37.2134] | 16.8303 [16.6427, 17.0206] | 0.9229 [0.6427, 1.2134] | -1.0077 [-1.3111, -0.7223] | -0.0077 [-0.2596, 0.2494] |
| 6 | 36.8864 [36.6288, 37.1515] | 16.8788 [16.6970, 17.0632] | 36.9152 [36.6400, 37.1748] | 16.8920 [16.7069, 17.0566] | 0.9152 [0.6400, 1.1748] | -1.0154 [-1.3034, -0.7198] | 0.0540 [-0.1954, 0.2956] |
| pre-offer | 36.5051 [36.2424, 36.7854] | 16.6641 [16.4823, 16.8434] | 36.5270 [36.2416, 36.7996] | 16.6658 [16.4704, 16.8561] | 0.5270 [0.2416, 0.7996] | -1.4036 [-1.7147, -1.0823] | -0.1722 [-0.4319, 0.0952] |

**4. Verdict.** **Description.** On the 389 agreements the pre-offer proposal gains .527 over 36 and loses 1.404 against actual points. Its lower payoff differs by −.172 [−.432, .095].

**5. Limit.** Assigned priorities in small-stakes dialogues. A scored proposal was never put to anyone. Writers cannot be held out across dialogues. The sources overlap earlier work. Enumerate all 64 splits. Maximize the product of expected points from independent order weights. Ties go to the first split in ascending food, water and firewood order for seat one. Fixed-turn cuts may extend past an offer.

**6. Withholding and release.** Individual records, texts, identities and fitted personal weights stay with the source. All available group statistics are reportable under DC.

**7. Tables and code.** [TP241-mediator.json](../../../docs/exchange/r43/dec21a/results/TP241-mediator.json) · [REGISTRATION.md](../../../docs/exchange/r43/dec21a/REGISTRATION.md) · [Report builder](../../../scripts/r48_reports.py)
