# TP294 · Training data separation

**The five sets passed the overlap checks.** Spark prepared 24,000 preference pairs from 24,000 distinct menus. Each set contains 4,800 different openings. This establishes a prerequisite for training. No selector or adapter was fitted, and no judge or model performance was measured.

## What was checked

The [split procedure](PREFERENCE_SPLIT.md) found 42,764 eligible distinct four-answer menus before exclusions. After grouping related menus and excluding matches to the held rosters, 32,541 components were available. Each selected menu contributed one comparison between a preferred answer and an alternative. The count describes menus. A single person may have supplied multiple choices.

| Check | Observed |
| --- | ---: |
| Evaluation openings in Q112 | 800 in 585 groups, 160 per fold |
| Audit openings chosen before judging | 320 distinct |
| Q113 roster | 400 in 217 groups, 80 per fold |
| Training pairs by set | 4,800 each across five sets |
| Shared training components between sets | 0 |
| Training components linked to held prompts or menus under the registered checks | 0 |

The original roster assertion stopped B09 before training data selection. It expected four groups across two Cheng studies. In B10 we verified four separate groups in **each** study, each confined to one fold. The original split, audit rule and evaluation inputs stayed fixed. Q114 remained withheld. Its opening hashes were checked only to exclude overlaps.

## Verification

After B10 exited and released its CPU lease, an independent readback verified all five saved index files and the audit index against their hashes. It confirmed the 24,000 distinct pair keys, no shared row, prompt or component across training sets, and no match to the normalized Q112, Q113 or Q114 prompts. This check cannot rule out unrelated phrasings of the same idea. The rows and index files remain private on Spark.

- Source SHA-256 `7cd747549d861f15e69c2f62b9c196c5999d29c53f1e7694e419649f80dd0552`
- Operator commit `41150e20c20dde888938d057f89b5fb056bc16e9`
- Component receipt SHA-256 `7ee68bc81876d983bcabf384f4111fe763876dccd693ac0991613be54dadd1cd`
- Audit selection SHA-256 `c1d1f6a069f9b2464950521af7290f9a280a8de1eb116a2a7eb6880a86ea22b3`

The next steps require separate evidence for the joint targets. A single reader's approval supplies no evidence about a partner's outcome or safety.
