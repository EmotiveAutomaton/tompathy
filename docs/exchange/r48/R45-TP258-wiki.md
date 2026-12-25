# R45-TP258-wiki · Which frozen encoders produced complete opening representations?

**1. Question and registration.** Which frozen encoders produced complete opening representations? Retain paired openings with distinct speakers, a later turn and no attack in the opening.

**2. Sample and exclusions.** Conversations Gone Awry, Wikipedia (Zhang et al., 2018). Ordered opening exchange. TP258-wiki-audit independently checked the input and all batch pins. 3,428 conversations in 1,714 matched pairs with 4,566 distinct opening speaker keys. At least 2,768 keys on each outcome. The unit is a pair. Exclude 380 of the 2,094 original pairs at the opening screen.

**3. Calibration.** TP258-cal recorded 0/100 null calls on both contrasts and 100/100 medium recoveries. No outcome model in this inventory. Exact counts have no sampling interval.

**4. Result.** **Description.** All 74 layers from four encoders have finite values in each opening. All 1,716 batches passed the independent integrity check.

| Encoder | Layers | Batches | Seconds | Padding discrepancy |
| --- | --- | --- | --- | --- |
| MiniLM | 6 | 429 | 151.954 | 0 |
| MPNet | 12 | 429 | 999.023 | 0 |
| Qwen | 24 | 429 | 3860.815 | 0 |
| SmolLM2 | 32 | 429 | 3755.488 | 0 |

**5. Competing explanations.** Compare the same first speaker encoded alone and with its batch, using the same tokenizer and 64-token ceiling.

**6. Engine decision.** Retain the four caches for the paired capacity comparison without re-encoding.

**7. Scope.** This pass makes no claim about future personal attacks or transfer to another forum.

[TP258-wiki.json](../../../docs/exchange/r45/dec23a/results/TP258-wiki.json) · [REGISTRATION.md](../../../docs/exchange/r45/dec23a/REGISTRATION.md) · [GPT_PREFLIGHT_REVIEW.md](../../../docs/exchange/r45/dec23a/GPT_PREFLIGHT_REVIEW.md) · [Report builder](../../../scripts/r48_reports.py)
