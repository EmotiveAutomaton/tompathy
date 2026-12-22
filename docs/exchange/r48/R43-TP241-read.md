# R43-TP241-read · How much of the full order is readable?

**1. Question and prediction.** How much of the full order is readable? Descriptive. No registered decision.

**2. Source and size.** Class P. CaSiNo, Chawla and colleagues, CC BY 4.0. Only the annotated subset and its Q62 turn vectors. 396 dialogues, 792 roles. Five folds keep partners together. Intervals use 2,000 paired whole-dialogue draws on fixed predictions.

**3. Registered quantities.**

| Cut | Exact order | First item | Name count | Reader minus names | Self-need count per role |
| --- | --- | --- | --- | --- | --- |
| 2 | 0.2525 [0.2235, 0.2803] | 0.4672 [0.4331, 0.5013] | 0.2287 [0.2163, 0.2414] | 0.0238 [-0.0055, 0.0528] | 0.2071 [0.1730, 0.2412] |
| 4 | 0.3106 [0.2778, 0.3434] | 0.5833 [0.5467, 0.6174] | 0.3011 [0.2824, 0.3203] | 0.0095 [-0.0246, 0.0429] | 0.5316 [0.4823, 0.5821] |
| 6 | 0.3384 [0.3056, 0.3712] | 0.6035 [0.5707, 0.6376] | 0.3173 [0.2950, 0.3409] | 0.0210 [-0.0160, 0.0589] | 0.8106 [0.7500, 0.8687] |
| pre-offer | 0.2790 [0.2475, 0.3119] | 0.5189 [0.4836, 0.5556] | 0.3058 [0.2803, 0.3319] | -0.0267 [-0.0640, 0.0133] | 1.2071 [1.1300, 1.2917] |

**4. Verdict.** **Description.** Order accuracy exceeds one sixth at all cuts. Each interval against item names includes zero.

**5. Limit.** Assigned priorities in small-stakes dialogues. A scored proposal was never put to anyone. Writers cannot be held out across dialogues. The sources overlap earlier work. Mean own turns through dialogue turn 2, 4, 6 or before the first formal offer. Zero vector if silent. Center and scale to unit root mean squared norm in each training fold. Ridge penalty 1 and softmax of six times the six scores. Count named items, sharing ties equally. Only unique exact annotation matches count for the separate self-need reference.

**6. Withholding and release.** Individual records, texts, identities and fitted personal weights stay with the source. All available group statistics are reportable under DC.

**7. Tables and code.** [TP241-read.json](../../../docs/exchange/r43/dec21a/results/TP241-read.json) · [REGISTRATION.md](../../../docs/exchange/r43/dec21a/REGISTRATION.md) · [Report builder](../../../scripts/r48_reports.py)
