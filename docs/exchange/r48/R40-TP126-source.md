# R40-TP126-source · Which talk-page representations from TP108 are available for the rotations?

**1. Question and prediction.** Which talk-page representations from TP108 are available for the rotations? Reuse existing vectors wherever they match the trained tag encoder.

**2. Source and size.** Class P. ConvoKit Wikipedia talk corpus (CC BY-SA 4.0). 391,294 messages from 38,462 speakers in 125,292 conversations.

**3. Registered quantities.**

Original base width 384. Saved tags 19. Frozen batches 3,913. Complete tag-encoder vectors available: False.

**4. Verdict.** **source bound.** The original messages are readable. Q61 is eligible for the missing tag-encoder vectors.

**5. Limit.** The previously retained base and the trained tag encoder use different weights.

**6. Withholding and release.** Individual records, texts, identities and fitted personal weights stay with the source. All available group statistics are reportable under DC.

**7. Tables and code.** [TP126-source.json](../../../docs/exchange/r40/block-05/results/TP126-source.json) · [w39_leg40.py](../../../scripts/w39_leg40.py) · [w39_leg40_sources.py](../../../scripts/w39_leg40_sources.py) · [Report builder](../../../scripts/r48_reports.py)
