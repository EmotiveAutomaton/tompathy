# R43-TP239-model · Do the three additional marks lower vote prediction loss on draw two?

**1. Question and prediction.** Do the three additional marks lower vote prediction loss on draw two? Descriptive comparison. The intervals use 2,000 whole-battle draws.

**2. Source and size.** Class P. Two Arena draws, 20,000 ballots each. TP228 exclusions for decisive comparisons. Q84 and Q90 supply finish and learning codes. Missing answers remain missing. Only decisive, unequal answers with nonempty turns enter the vote comparisons.

**3. Registered quantities.**

| Model | Validation loss | Penalty | Scale | Test loss |
| --- | --- | --- | --- | --- |
| TP228 context | 0.6152144 | 10 | 1 | 0.5981872 |
| Context plus three marks | 0.6148324 | 10 | 1 | 0.5970346 |

**4. Verdict.** **Description.** Fit on 9,647, selected on 2,386 and tested on 12,047 battles. Paired loss reduction +0.001153 nats per decision [+0.000327, +0.001937]. Both models use length, finish and the older short refusal cue. Gains measure added information.

**5. Limit.** One vote per dialogue. Both draws have been examined before. No human judged the literal marks. Offering a route can also mean writing a longer answer. A vote cannot show later benefit. The original Q78 gate and job B together cover 36,263 of 40,000 sides. Q90 covers 36,204 sides on draw two. TP162 supported descriptive use only.

**6. Withholding and release.** Individual records, texts, identities and fitted personal weights stay with the source. All available group statistics are reportable under DC.

**7. Tables and code.** [TP239-model.json](../../../docs/exchange/r43/dec21a/results/TP239-model.json) · [REGISTRATION.md](../../../docs/exchange/r43/dec21a/REGISTRATION.md) · [Report builder](../../../scripts/r48_reports.py)
